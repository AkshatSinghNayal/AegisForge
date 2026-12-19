"""Internal-only aggregates, collected off the HTTP scrape path.

These deliberate operator-wide queries return counts, never tenant records/IDs.
Unknown dependencies export NaN and up=0 instead of stale/fabricated zeros.
"""

import asyncio
import time

from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from aegis_api.settings import Settings
from aegis_api.telemetry import quoted, runtime

AGGREGATES = text("""
SELECT 'scans' AS family, state::text AS label, count(*)::float AS value
FROM scans WHERE created_at >= now() - interval '24 hours'
 OR state NOT IN ('completed','failed','cancelled','timed_out','draft') GROUP BY state
UNION ALL
SELECT 'reports', state::text, count(*)::float FROM reports
WHERE created_at >= now() - interval '24 hours' OR state='pending' GROUP BY state
UNION ALL
SELECT 'notifications', state::text, count(*)::float FROM notification_deliveries
WHERE created_at >= now() - interval '24 hours' OR state IN ('pending','failed')
GROUP BY state
UNION ALL
SELECT 'enrichment', status::text, count(*)::float FROM ai_analyses
WHERE created_at >= now() - interval '24 hours' GROUP BY status
UNION ALL
SELECT 'policy', outcome::text, count(*)::float FROM policy_evaluations
WHERE created_at >= now() - interval '24 hours' GROUP BY outcome
UNION ALL
SELECT 'identity_mail', status, count(*)::float FROM mail_deliveries
WHERE created_at >= now() - interval '24 hours' OR status='pending' GROUP BY status
UNION ALL
SELECT 'scan_duration', 'mean', avg(extract(epoch FROM (finished_at-started_at)))::float
FROM scans WHERE finished_at >= now() - interval '24 hours'
AND finished_at >= started_at AND NOT is_demo
UNION ALL
SELECT 'scan_duration', 'max', max(extract(epoch FROM (finished_at-started_at)))::float
FROM scans WHERE finished_at >= now() - interval '24 hours'
AND finished_at >= started_at AND NOT is_demo
""")
LABELS = frozenset(
    (
        "draft",
        "queued",
        "validating_target",
        "preparing_scanner",
        "spidering",
        "passive_scanning",
        "active_scanning",
        "collecting_results",
        "normalizing",
        "enriching",
        "evaluating_policy",
        "generating_report",
        "completed",
        "failed",
        "cancelled",
        "timed_out",
        "pending",
        "complete",
        "expired",
        "sent",
        "dead_letter",
        "none",
        "mock",
        "degraded",
        "pass",
        "warn",
        "fail",
        "discarded",
        "mean",
        "max",
        "running",
        "skipped",
        "generating",
        "sending",
        "disabled",
        "incomplete",
    )
)


async def sample(
    sessions: async_sessionmaker[AsyncSession], redis: Redis, config: Settings
) -> str:
    lines: list[str] = []
    lines.append("# TYPE aegis_provider_configured gauge")
    for provider, enabled in {
        "gemini": config.ai_provider == "gemini",
        "email": bool(config.smtp_host),
        "s3": config.report_storage == "s3",
        "zap": config.scanner_provider == "zap",
    }.items():
        lines.append(
            f'aegis_provider_configured{{provider="{provider}"}} {int(enabled)}'
        )
    try:
        async with asyncio.timeout(config.dependency_timeout_seconds):
            async with sessions() as db:
                rows = (await db.execute(AGGREGATES)).all()
        lines += ["# TYPE aegis_database_up gauge", "aegis_database_up 1"]
        lines += [
            "# TYPE aegis_records_window gauge",
            "# TYPE aegis_scan_duration_seconds gauge",
        ]
        for family, label, value in rows:
            if family not in {
                "scans",
                "reports",
                "notifications",
                "enrichment",
                "policy",
                "identity_mail",
                "scan_duration",
            }:
                continue
            label = label if label in LABELS else "other"
            name = (
                "aegis_scan_duration_seconds"
                if family == "scan_duration"
                else "aegis_records_window"
            )
            dimension = (
                f'stat="{label}"'
                if family == "scan_duration"
                else f'family="{family}",state="{label}"'
            )
            lines.append(
                f"{name}{{{dimension}}} {float(value) if value is not None else 'NaN'}"
            )
    except Exception:
        lines += ["# TYPE aegis_database_up gauge", "aegis_database_up 0"]
    lines += ["# TYPE aegis_queue_depth gauge", "# TYPE aegis_workers_alive gauge"]
    try:
        async with asyncio.timeout(config.dependency_timeout_seconds):
            queues = await asyncio.gather(redis.llen("celery"), redis.llen("zap"))
            alive = {"general": 0, "zap": 0}
            seen: set[bytes | str] = set()
            truncated = False
            # Bound both the work and exported dimensions, including hostile Redis keys.
            cursor = 0
            for _ in range(16):
                cursor, keys = await redis.scan(
                    cursor, match="telemetry:worker:alive:*", count=100
                )
                if len(keys) > 100:
                    truncated = True
                for key in keys[:100]:
                    if key in seen:
                        continue
                    seen.add(key)
                    value = await redis.get(key)
                    kind = value.decode() if isinstance(value, bytes) else value
                    if kind in alive:
                        alive[kind] += 1
                if cursor == 0:
                    break
            truncated = truncated or cursor != 0
            worker_values = await redis.hgetall("telemetry:worker:metrics")
        lines += ["# TYPE aegis_broker_up gauge", "aegis_broker_up 1"]
        for queue, count in zip(("celery", "zap"), queues, strict=True):
            lines.append(f'aegis_queue_depth{{queue="{queue}"}} {count}')
        for kind, count in alive.items():
            lines.append(
                f'aegis_workers_alive{{kind="{kind}"}} {"NaN" if truncated else count}'
            )
        lines += [
            "# TYPE aegis_worker_stage_attempts_total counter",
            "# TYPE aegis_worker_stage_seconds_total counter",
            "# TYPE aegis_zap_failures_total counter",
        ]
        zap_failures = worker_values.get(
            b"zap_failures", worker_values.get("zap_failures", 0)
        )
        lines.append(f"aegis_zap_failures_total {int(zap_failures)}")
        for key, value in worker_values.items():
            raw = key.decode() if isinstance(key, bytes) else key
            parts = raw.split(":")
            if len(parts) != 3:
                continue
            stat, stage, outcome = parts
            if (
                stat not in {"count", "seconds"}
                or stage not in LABELS
                or outcome not in {"ok", "failure", "duplicate", "unavailable"}
            ):
                continue
            number = float(value)
            name = (
                "aegis_worker_stage_attempts_total"
                if stat == "count"
                else "aegis_worker_stage_seconds_total"
            )
            lines.append(
                f'{name}{{stage="{quoted(stage)}",outcome="{outcome}"}} {number}'
            )
    except Exception:
        lines += ["# TYPE aegis_broker_up gauge", "aegis_broker_up 0"]
        for queue in ("celery", "zap"):
            lines.append(f'aegis_queue_depth{{queue="{queue}"}} NaN')
        for kind in ("general", "zap"):
            lines.append(f'aegis_workers_alive{{kind="{kind}"}} NaN')
    return "\n".join(lines) + "\n"


async def collect(
    sessions: async_sessionmaker[AsyncSession],
    redis: Redis,
    config: Settings,
    stop: asyncio.Event,
) -> None:
    while not stop.is_set():
        snapshot = await sample(sessions, redis, config)
        with runtime.lock:
            runtime.snapshot, runtime.snapshot_at = snapshot, time.time()
        try:
            await asyncio.wait_for(stop.wait(), config.telemetry_interval_seconds)
        except TimeoutError:
            pass
