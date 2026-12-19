"""Real Redis atomicity/TTL tests; no flushdb and no shared application key deletion."""

import asyncio
import os
from uuid import uuid4

import httpx
import pytest
from fastapi import FastAPI
from pydantic import SecretStr
from redis.asyncio import Redis

from aegis_api.abuse import AbuseStore
from aegis_api.abuse_middleware import AbuseMetrics, AbuseMiddleware
from aegis_api.settings import Settings

pytestmark = pytest.mark.integration


def config(**overrides):
    return Settings(
        database_url=SecretStr("postgresql+asyncpg://test:test@localhost/test"),
        redis_url=SecretStr("redis://localhost/15"),
        abuse_general_limit=3,
        abuse_auth_limit=2,
        abuse_block_ttl=1,
        **overrides,
    )


@pytest.fixture
async def store():
    url = os.environ.get("AEGIS_TEST_REDIS_URL") or (
        os.environ.get("AEGIS_REDIS_URL")
        if os.environ.get("AEGIS_PROFILE") == "test"
        else None
    )
    if not url:
        pytest.skip("AEGIS_TEST_REDIS_URL required for real Redis verification")
    redis = Redis.from_url(url, socket_connect_timeout=1, socket_timeout=1)
    prefix = "abuse-test:" + uuid4().hex + ":"
    result = AbuseStore(redis, config(), prefix)
    try:
        await redis.ping()
        yield result
    finally:
        keys = [key async for key in redis.scan_iter(prefix + "*")]
        if keys:
            await redis.delete(*keys)
        await redis.aclose()


async def test_burst_under_limit_expiry_and_audit(store):
    ip = "192.0.2.4"
    assert [await store.check(ip, False) for _ in range(3)] == [0, 0, 0]
    assert await store.check(ip, False) == 1
    assert await store.redis.sismember(store.prefix + "blocked_ips", ip)
    assert await store.check(ip, False) == 1
    await asyncio.sleep(1.1)
    assert await store.check(ip, False) == 0
    assert not await store.redis.sismember(store.prefix + "blocked_ips", ip)
    rows = await store.redis.xrange(store.prefix + "abuse:audit")
    assert [r[1][b"action"] for r in rows] == [b"block", b"unblock"]
    assert rows[0][1][b"actor"] == b"system:rate-limit"
    assert rows[1][1][b"reason"] == b"expired"


async def test_sliding_window_and_auth_bucket(store):
    assert await store.check("192.0.2.1", True) == 0
    await asyncio.sleep(0.55)
    assert await store.check("192.0.2.1", True) == 0
    await asyncio.sleep(0.55)
    assert await store.check("192.0.2.1", True) == 0
    assert await store.check("192.0.2.1", True) == 1


async def test_concurrent_burst_single_block_audit(store):
    results = await asyncio.gather(
        *[store.check("192.0.2.8", False) for _ in range(30)]
    )
    assert results.count(0) == 3 and results.count(1) == 27
    assert len(await store.redis.xrange(store.prefix + "abuse:audit")) == 1


async def test_manual_unblock_allowlist_and_audit(store):
    store.config.abuse_allowlist = ["192.0.2.0/25", "2001:db8::/32"]
    for ip in ["192.0.2.1", "2001:db8::5"]:
        assert [await store.check(ip, True) for _ in range(5)] == [0] * 5
        with pytest.raises(ValueError):
            await store.block(ip, "grafana_alert", 10)
    assert await store.block("192.0.2.200", "grafana_alert", 10) == 10
    assert await store.unblock("192.0.2.200", "user:test-admin")
    assert not await store.unblock("192.0.2.200", "user:test-admin")
    assert await store.check("192.0.2.200", False) == 0
    rows = await store.redis.xrange(store.prefix + "abuse:audit")
    assert rows[0][1][b"actor"] == b"system:grafana-alert"
    assert rows[1][1][b"actor"] == b"user:test-admin"
    assert rows[0][1][b"ttl_seconds"] == b"10"
    assert rows[1][1][b"ip"] == b"192.0.2.200"


def app_for(store, monkeypatch):
    app = FastAPI()
    app.state.redis = store.redis
    metrics = AbuseMetrics()
    monkeypatch.setattr("aegis_api.abuse_middleware.AbuseStore", lambda *args: store)
    app.add_middleware(AbuseMiddleware, config=store.config, metrics=metrics)

    @app.get("/api/test/{item}")
    async def ok(item: str):
        return {"ok": True}

    return app, metrics


async def test_forged_headers_cannot_evade_or_target_other_ip(store, monkeypatch):
    app, metrics = app_for(store, monkeypatch)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app, client=("192.0.2.5", 1)),
        base_url="http://public:8000",
    ) as client:
        responses = [
            await client.get(
                "/api/test/item", headers={"X-Forwarded-For": f"198.51.100.{i}"}
            )
            for i in range(6)
        ]
    assert [r.status_code for r in responses] == [200, 200, 200, 429, 429, 429]
    assert responses[-1].headers["Retry-After"] == "1"
    assert await store.check("198.51.100.4", False) == 0
    output = metrics.render(1, 1)
    assert "192.0.2" not in output and "198.51.100" not in output
    assert 'route="/api/test/{item}"' in output


async def test_trusted_proxy_uses_real_client(store, monkeypatch):
    store.config.trusted_proxy_cidrs = ["10.0.0.0/8"]
    app, _ = app_for(store, monkeypatch)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app, client=("10.0.0.2", 1)),
        base_url="http://public:8000",
    ) as client:
        for _ in range(3):
            assert (
                await client.get(
                    "/api/test/item",
                    headers={"X-Forwarded-For": "1.1.1.1, 192.0.2.1, 10.0.0.1"},
                )
            ).status_code == 200
        assert (
            await client.get(
                "/api/test/item",
                headers={"X-Forwarded-For": "8.8.8.8, 192.0.2.1, 10.0.0.1"},
            )
        ).status_code == 429
        assert (
            await client.get("/api/test/item", headers={"X-Forwarded-For": "192.0.2.2"})
        ).status_code == 200


async def test_redis_down_fail_open_and_safe_metric(monkeypatch, caplog):
    from redis.exceptions import ConnectionError

    class Down:
        config = config()
        redis = None

        async def check(self, *args):
            raise ConnectionError("SECRET_CANARY")

    app, metrics = app_for(Down(), monkeypatch)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app, client=("192.0.2.1", 1)),
        base_url="http://public:8000",
    ) as client:
        assert (await client.get("/api/test/SECRET_CANARY")).status_code == 200
    assert metrics.redis_errors == 1
    assert "SECRET_CANARY" not in caplog.text
    assert "SECRET_CANARY" not in metrics.render(0, 0)


async def test_auth_and_general_windows_are_independent_and_unblock_resets(store):
    for _ in range(3):
        assert await store.check("192.0.2.99", False) == 0
    assert await store.check("192.0.2.99", True) == 0
    assert await store.check("192.0.2.99", True) == 0
    assert await store.check("192.0.2.99", True) == 1
    assert await store.unblock("192.0.2.99", "user:test-admin")
    assert await store.check("192.0.2.99", True) == 0
    assert await store.check("192.0.2.99", False) == 0


async def test_health_and_sse_only_count_connect(store, monkeypatch):
    from fastapi.responses import StreamingResponse

    app, metrics = app_for(store, monkeypatch)

    @app.get("/health/live")
    async def health():
        return {"status": "alive"}

    @app.get("/api/events")
    async def stream():
        async def events():
            for _ in range(20):
                yield b"data: synthetic\n\n"

        return StreamingResponse(events(), media_type="text/event-stream")

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app, client=("192.0.2.9", 123)),
        base_url="http://public:8000",
    ) as client:
        for _ in range(10):
            assert (await client.get("/health/live")).status_code == 200
        for _ in range(3):
            response = await client.get("/api/events")
            assert (
                response.status_code == 200 and response.text.count("synthetic") == 20
            )
        assert (await client.get("/api/events")).status_code == 429
    assert metrics.requests[("/api/events", "2xx", "allowed")] == 3
