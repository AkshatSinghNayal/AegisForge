"""Bounded operational telemetry. No paths, IPs, tenant IDs or payload labels."""

import math
import resource
import threading
import time
from collections import Counter, defaultdict
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Literal

from starlette.types import ASGIApp, Message, Receive, Scope, Send

Provider = Literal["gemini", "mock", "s3", "email", "slack", "github", "webhook"]
PROVIDERS = frozenset(("gemini", "mock", "s3", "email", "slack", "github", "webhook"))
BUCKETS = (0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 15.0, 60.0)


def quoted(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


class Telemetry:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.requests: Counter[tuple[str, str, str]] = Counter()
        self.latency: dict[tuple[str, str], list[float]] = {}
        self.providers: Counter[tuple[str, str]] = Counter()
        self.provider_seconds: dict[str, float] = defaultdict(float)
        self.operations: Counter[tuple[str, str]] = Counter()
        self.operation_seconds: dict[str, float] = defaultdict(float)
        self.inflight = 0
        self.started = time.monotonic()
        self.snapshot = ""
        self.snapshot_at = 0.0

    def observe_http(
        self, route: str, method: str, status: int, seconds: float
    ) -> None:
        with self.lock:
            # Router-owned templates only; bounded even with dynamically mounted apps.
            if (route, method) not in self.latency and len(self.latency) >= 512:
                route, method = "other", "OTHER"
            status_class = f"{status // 100}xx"
            self.requests[(route, method, status_class)] += 1
            values = self.latency.setdefault(
                (route, method), [0.0] * (len(BUCKETS) + 2)
            )
            for index, bound in enumerate(BUCKETS):
                values[index] += seconds <= bound
            values[-2] += 1
            values[-1] += seconds

    def observe_provider(self, provider: str, outcome: str, seconds: float) -> None:
        if provider not in PROVIDERS or outcome not in {"success", "failure", "open"}:
            raise ValueError("Unknown telemetry dimension")
        with self.lock:
            self.providers[(provider, outcome)] += 1
            self.provider_seconds[provider] += seconds

    def observe_operation(self, operation: str, outcome: str, seconds: float) -> None:
        if operation not in {"enrichment", "report"} or outcome not in {
            "success",
            "failure",
            "degraded",
            "deferred",
        }:
            raise ValueError("Unknown operation dimension")
        with self.lock:
            self.operations[(operation, outcome)] += 1
            self.operation_seconds[operation] += seconds

    def render(self) -> str:
        with self.lock:
            lines = ["# TYPE aegis_http_requests_total counter"]
            for (route, method, status), count in sorted(self.requests.items()):
                lines.append(
                    f'aegis_http_requests_total{{route="{quoted(route)}",'
                    f'method="{method}",status_class="{status}"}} {count}'
                )
            lines.append("# TYPE aegis_http_response_start_seconds histogram")
            for (route, method), values in sorted(self.latency.items()):
                labels = f'route="{quoted(route)}",method="{method}"'
                for index, bound in enumerate(BUCKETS):
                    lines.append(
                        f"aegis_http_response_start_seconds_bucket{{{labels},"
                        f'le="{bound}"}} {values[index]}'
                    )
                lines += [
                    f'aegis_http_response_start_seconds_bucket{{{labels},le="+Inf"}} '
                    f"{values[-2]}",
                    f"aegis_http_response_start_seconds_count{{{labels}}} {values[-2]}",
                    f"aegis_http_response_start_seconds_sum{{{labels}}} {values[-1]}",
                ]
            lines += [
                "# TYPE aegis_http_inflight gauge",
                f"aegis_http_inflight {self.inflight}",
                "# TYPE aegis_provider_attempts_total counter",
            ]
            for (provider, outcome), count in sorted(self.providers.items()):
                lines.append(
                    f'aegis_provider_attempts_total{{provider="{provider}",'
                    f'outcome="{outcome}"}} {count}'
                )
            lines.append("# TYPE aegis_provider_duration_seconds_total counter")
            for provider, value in sorted(self.provider_seconds.items()):
                lines.append(
                    f'aegis_provider_duration_seconds_total{{provider="{provider}"}} '
                    f"{value}"
                )
            usage = resource.getrusage(resource.RUSAGE_SELF)
            lines.append("# TYPE aegis_operations_total counter")
            for (operation, outcome), count in sorted(self.operations.items()):
                lines.append(
                    f'aegis_operations_total{{operation="{operation}",'
                    f'outcome="{outcome}"}} {count}'
                )
            lines.append("# TYPE aegis_operation_duration_seconds_total counter")
            for operation, duration in sorted(self.operation_seconds.items()):
                lines.append(
                    "aegis_operation_duration_seconds_total"
                    f'{{operation="{operation}"}} {duration}'
                )
            lines += [
                "# TYPE aegis_process_cpu_seconds_total counter",
                f"aegis_process_cpu_seconds_total {usage.ru_utime + usage.ru_stime}",
                "# TYPE aegis_process_max_rss_bytes gauge",
                f"aegis_process_max_rss_bytes {usage.ru_maxrss * 1024}",
                "# TYPE aegis_snapshot_age_seconds gauge",
                "aegis_snapshot_age_seconds "
                + (
                    str(max(0.0, time.time() - self.snapshot_at))
                    if self.snapshot_at
                    else "NaN"
                ),
            ]
            return "\n".join(lines) + "\n" + self.snapshot


runtime = Telemetry()


class HTTPMetrics:
    def __init__(self, app: ASGIApp, metrics: Telemetry) -> None:
        self.app, self.metrics = app, metrics

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["path"].rstrip("/") == "/metrics":
            await self.app(scope, receive, send)
            return
        started = time.monotonic()
        observed = False
        with self.metrics.lock:
            self.metrics.inflight += 1

        def record(status: int) -> None:
            nonlocal observed
            if observed:
                return
            observed = True
            route = getattr(scope.get("route"), "path", None) or "unmatched"
            method = scope.get("method", "OTHER")
            if method not in {
                "GET",
                "POST",
                "PUT",
                "PATCH",
                "DELETE",
                "HEAD",
                "OPTIONS",
            }:
                method = "OTHER"
            self.metrics.observe_http(route, method, status, time.monotonic() - started)

        async def response(message: Message) -> None:
            if message["type"] == "http.response.start":
                record(message["status"])
            await send(message)

        try:
            await self.app(scope, receive, response)
        except Exception:
            record(500)
            raise
        finally:
            with self.metrics.lock:
                self.metrics.inflight -= 1


@contextmanager
def provider_attempt(provider: str) -> Iterator[None]:
    started = time.monotonic()
    outcome = "success"
    try:
        yield
    except BaseException:
        outcome = "failure"
        raise
    finally:
        seconds = time.monotonic() - started
        if math.isfinite(seconds):
            runtime.observe_provider(provider, outcome, seconds)
