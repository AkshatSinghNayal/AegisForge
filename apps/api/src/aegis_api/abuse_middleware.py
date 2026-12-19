"""Pre-routing enforcement. Dependency failure only fails open here."""

import asyncio
import logging
from collections import Counter
from uuid import uuid4

from redis.exceptions import RedisError
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from aegis_api.abuse import AbuseStore
from aegis_api.client_ip import address, contains, resolve_client_ip
from aegis_api.settings import Settings

AUTH_PATHS = frozenset(
    "/api/v1/auth/" + p
    for p in ("sign-in", "register", "forgot-password", "reset-password")
)
INTERNAL_PATHS = frozenset(("/metrics", "/internal/v1/abuse/block"))


class AbuseMetrics:
    def __init__(self) -> None:
        self.requests: Counter[tuple[str, str, str]] = Counter()
        self.redis_errors = 0
        self.last_blocks_total = 0

    def redis_failure(self) -> None:
        self.redis_errors += 1
        logging.getLogger("aegis.abuse").warning(
            "", extra={"event": "abuse_redis_unavailable"}
        )

    def render(self, total: int, current: int | str) -> str:
        lines = ["# TYPE abuse_requests_total counter"]
        for (route, status, outcome), count in sorted(self.requests.items()):
            lines.append(
                f'abuse_requests_total{{route="{route}",status_class="{status}",'
                f'outcome="{outcome}"}} {count}'
            )
        lines += [
            "# TYPE blocks_total counter",
            f"blocks_total {total}",
            "# TYPE current_blocked_ips gauge",
            f"current_blocked_ips {current}",
            "# TYPE abuse_redis_errors_total counter",
            f"abuse_redis_errors_total {self.redis_errors}",
        ]
        return "\n".join(lines) + "\n"


def internal_caller(scope: Scope, config: Settings) -> bool:
    try:
        return scope["server"][1] == config.abuse_internal_port and contains(
            address(scope["client"][0]), config.abuse_internal_cidrs
        )
    except (ValueError, KeyError, TypeError):
        return False


class AbuseMiddleware:
    def __init__(self, app: ASGIApp, config: Settings, metrics: AbuseMetrics):
        self.app, self.config, self.metrics = app, config, metrics

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = scope["path"]
        internal = path.rstrip("/") in INTERNAL_PATHS or path.startswith("/internal/")
        if internal and not internal_caller(scope, self.config):
            await JSONResponse({"detail": "Not found"}, status_code=404)(
                scope, receive, send
            )
            return
        # The internal listener never serves public API routes or credentials.
        if (
            scope.get("server", ("", 0))[1] == self.config.abuse_internal_port
            and not internal
        ):
            await JSONResponse({"detail": "Not found"}, status_code=404)(
                scope, receive, send
            )
            return
        exempt = internal or path in ("/health/live", "/health/ready")
        ip = resolve_client_ip(scope, self.config.trusted_proxy_cidrs)
        outcome = "allowed"
        retry = 0
        if not exempt and path.startswith("/api/"):
            store = getattr(scope["app"].state, "abuse_store", None) or AbuseStore(
                scope["app"].state.redis, self.config
            )
            try:
                async with asyncio.timeout(0.5):
                    retry = await store.check(ip, path.rstrip("/") in AUTH_PATHS)
            except (RedisError, TimeoutError, OSError):
                self.metrics.redis_failure()
            if retry:
                outcome = "blocked"

        async def observed(message: Message) -> None:
            if message["type"] == "http.response.start":
                # Framework templates only; unmatched/blocked paths use fixed buckets.
                route = getattr(scope.get("route"), "path", None) or (
                    "blocked" if retry else "unmatched"
                )
                status = f"{message['status'] // 100}xx"
                if message["status"] == 429:
                    headers = list(message.get("headers", []))
                    if not any(k.lower() == b"retry-after" for k, _ in headers):
                        headers.append((b"retry-after", b"60"))
                    message["headers"] = headers
                if not exempt:
                    self.metrics.requests[(route, status, outcome)] += 1
            await send(message)

        if retry:
            await JSONResponse(
                {
                    "error": {
                        "code": "ip_blocked",
                        "message": "Try again later.",
                        "details": [],
                        "request_id": str(uuid4()),
                    }
                },
                status_code=429,
                headers={"Retry-After": str(retry), "Cache-Control": "no-store"},
            )(scope, receive, observed)
        else:
            await self.app(scope, receive, observed)
