from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import httpx
import pytest
from pydantic import SecretStr
from starlette.requests import Request
from test_abuse import store as store  # noqa: F401

from aegis_api import abuse_routes
from aegis_api.conventions import APIError
from aegis_api.db.enums import Role
from aegis_api.main import create_app

SECRET = "synthetic-internal-secret-canary-123456789"


pytestmark = pytest.mark.integration


def make_app(store):
    store.config.abuse_internal_cidrs = ["172.29.91.0/24"]
    store.config.abuse_internal_secret = SecretStr(SECRET)
    app = create_app(store.config)
    app.state.redis = store.redis
    app.state.abuse_store = store

    async def service():
        yield store

    app.dependency_overrides[abuse_routes.store] = service
    return app


async def test_internal_auth_network_validation_metrics_and_audit(store):
    app = make_app(store)
    body = {"ip": "192.0.2.10", "reason": "grafana_alert", "ttl_seconds": 5}
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app, client=("172.29.91.8", 123)),
        base_url="http://internal:8001",
    ) as client:
        for headers in [{}, {"X-Abuse-Secret": "wrong"}]:
            assert (
                await client.post(
                    "/internal/v1/abuse/block", json=body, headers=headers
                )
            ).status_code == 401
        client.headers["X-Abuse-Secret"] = SECRET
        response = await client.post("/internal/v1/abuse/block", json=body)
        assert response.status_code == 200
        assert response.json() == {"retry_after": 5}
        for overrides in [
            {"ip": "not-an-ip"},
            {"ttl_seconds": 3601},
            {"ttl_seconds": 0},
            {"reason": SECRET},
        ]:
            response = await client.post(
                "/internal/v1/abuse/block", json={**body, **overrides}
            )
            assert response.status_code == 422
            assert SECRET not in response.text
        response = await client.get("/metrics")
        assert response.status_code == 200
        assert "blocks_total 1" in response.text
        assert "current_blocked_ips 1" in response.text
        assert SECRET not in response.text and body["ip"] not in response.text
        assert (await client.get("/api/v1/auth/csrf")).status_code == 404
    rows = await store.redis.xrange(store.prefix + "abuse:audit")
    assert len(rows) == 1 and rows[0][1][b"ip"] == b"192.0.2.10"
    assert SECRET.encode() not in repr(rows).encode()
    # An external peer cannot use the internal port even with a valid credential/XFF.
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app, client=("192.0.2.3", 123)),
        base_url="http://internal:8001",
    ) as client:
        for path in ["/metrics", "/internal/v1/abuse/block"]:
            response = await client.post(
                path,
                json=body,
                headers={"X-Abuse-Secret": SECRET, "X-Forwarded-For": "172.29.91.8"},
            )
            assert response.status_code == 404
    # Internal peers cannot reach controls via the public port either.
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app, client=("172.29.91.8", 123)),
        base_url="http://public:8000",
    ) as client:
        assert (await client.get("/metrics")).status_code == 404
        assert (
            await client.post(
                "/internal/v1/abuse/block",
                json=body,
                headers={"X-Abuse-Secret": SECRET},
            )
        ).status_code == 404


@pytest.mark.parametrize(
    "role,allowed",
    [
        (Role.OWNER, True),
        (Role.ADMIN, True),
        (Role.DEVELOPER, False),
        (Role.VIEWER, False),
    ],
)
async def test_operator_role_and_explicit_org_scope(store, monkeypatch, role, allowed):
    app = make_app(store)
    org, user = uuid4(), uuid4()
    store.config.abuse_admin_organization_id = str(org)
    check = AsyncMock(return_value=SimpleNamespace(role=role))
    monkeypatch.setattr(abuse_routes, "membership", check)
    request = Request({"type": "http", "app": app})
    actor = (SimpleNamespace(id=user), None)
    if allowed:
        assert await abuse_routes.operator(request, actor, None) == "user:" + str(user)
    else:
        with pytest.raises(APIError) as error:
            await abuse_routes.operator(request, actor, None)
        assert error.value.status == 403
    assert check.call_args.args[0] == org
    store.config.abuse_admin_organization_id = ""
    with pytest.raises(APIError) as error:
        await abuse_routes.operator(request, actor, None)
    assert error.value.status == 403


async def test_admin_unblock_endpoint_and_csrf(store, monkeypatch):
    store.config.abuse_general_limit = 50
    app = make_app(store)

    async def actor():
        return "user:test-admin"

    app.dependency_overrides[abuse_routes.operator] = actor
    await store.block("192.0.2.10", "grafana_alert", 10)
    # Exercise CSRF against synthetic requests and real Redis state.
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app, client=("192.0.2.50", 123)),
        base_url=store.config.app_origin,
    ) as client:
        # Override the session for this isolated CSRF check.
        from aegis_api import auth

        async def db():
            yield SimpleNamespace(add=lambda value: None, commit=AsyncMock())

        app.dependency_overrides[auth.session] = db
        response = await client.get("/api/v1/admin/abuse/blocks")
        assert (
            response.status_code == 200
            and response.json()["items"][0]["ip"] == "192.0.2.10"
        )
        response = await client.post(
            "/api/v1/admin/abuse/unblock", json={"ip": "192.0.2.10"}
        )
        assert response.status_code == 403
        csrf = (await client.get("/api/v1/auth/csrf")).json()["csrf_token"]
        response = await client.post(
            "/api/v1/admin/abuse/unblock",
            json={"ip": "192.0.2.10"},
            headers={"Origin": store.config.app_origin, "X-CSRF-Token": csrf},
        )
        assert response.status_code == 200 and response.json()["unblocked"]
        rows = await store.redis.xrange(store.prefix + "abuse:audit")
        assert rows[-1][1][b"action"] == b"unblock"
        assert rows[-1][1][b"actor"] == b"user:test-admin"


async def test_metrics_survive_redis_outage_without_sensitive_labels(
    store, monkeypatch
):
    from redis.exceptions import ConnectionError

    app = make_app(store)
    monkeypatch.setattr(
        store, "execute", AsyncMock(side_effect=ConnectionError(SECRET))
    )
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app, client=("172.29.91.8", 123)),
        base_url="http://internal:8001",
    ) as client:
        response = await client.get("/metrics")
        assert response.status_code == 200
        assert "abuse_redis_errors_total 1" in response.text
        assert "current_blocked_ips NaN" in response.text
        assert SECRET not in response.text and "172.29.91.8" not in response.text


async def test_internal_allowlist_and_dependency_outage_fail_closed(store, monkeypatch):
    from redis.exceptions import ConnectionError

    app = make_app(store)
    store.config.abuse_allowlist = ["192.0.2.0/24"]
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app, client=("172.29.91.8", 123)),
        base_url="http://internal:8001",
        headers={"X-Abuse-Secret": SECRET},
    ) as client:
        body = {"ip": "192.0.2.1", "reason": "grafana_alert", "ttl_seconds": 10}
        assert (
            await client.post("/internal/v1/abuse/block", json=body)
        ).status_code == 409
        assert not await store.redis.sismember(
            store.prefix + "blocked_ips", "192.0.2.1"
        )
        # Use the real dependency exception boundary; no Redis command can succeed.
        app.dependency_overrides.pop(abuse_routes.store)
        monkeypatch.setattr(
            app.state.redis, "eval", AsyncMock(side_effect=ConnectionError(SECRET))
        )
        response = await client.post(
            "/internal/v1/abuse/block", json={**body, "ip": "198.51.100.1"}
        )
        assert response.status_code == 503 and SECRET not in response.text
