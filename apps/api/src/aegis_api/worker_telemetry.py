"""Broker-only worker heartbeat and bounded metrics; no infrastructure access."""

import logging
import threading
import time
from uuid import uuid4

from redis import Redis

from aegis_api.scanner import StageRequest
from aegis_api.settings import WorkerSettings

stop = threading.Event()
thread: threading.Thread | None = None


def heartbeat(config: WorkerSettings) -> None:
    key = "telemetry:worker:alive:" + uuid4().hex
    kind = "zap" if config.scanner_provider == "zap" else "general"
    while not stop.is_set():
        try:
            with Redis.from_url(
                config.redis_url.get_secret_value(),
                socket_timeout=2,
                socket_connect_timeout=2,
            ) as redis:
                redis.set(key, kind, ex=45)
        except Exception:
            logging.getLogger("aegis.worker").warning(
                "", extra={"event": "worker_heartbeat_unavailable"}
            )
        stop.wait(15)
    try:
        with Redis.from_url(
            config.redis_url.get_secret_value(),
            socket_timeout=2,
            socket_connect_timeout=2,
        ) as redis:
            redis.delete(key)
    except Exception:
        pass  # TTL remains the fallback for hard kills or broker outages.


def start(config: WorkerSettings) -> None:
    global thread
    stop.clear()
    thread = threading.Thread(target=heartbeat, args=(config,), daemon=True)
    thread.start()


def close() -> None:
    stop.set()
    if thread:
        thread.join(timeout=5)


def record(
    config: WorkerSettings, request: StageRequest, outcome: str, started: float
) -> None:
    if outcome not in {"ok", "failure", "duplicate", "unavailable"}:
        raise ValueError("Unknown worker outcome")
    try:
        with Redis.from_url(
            config.redis_url.get_secret_value(),
            socket_timeout=2,
            socket_connect_timeout=2,
        ) as redis:
            with redis.pipeline() as pipe:
                if config.scanner_provider == "zap" and outcome in {
                    "failure",
                    "unavailable",
                }:
                    pipe.hincrby("telemetry:worker:metrics", "zap_failures", 1)
                pipe.hincrby(
                    "telemetry:worker:metrics",
                    f"count:{request.stage.value}:{outcome}",
                    1,
                )
                pipe.hincrbyfloat(
                    "telemetry:worker:metrics",
                    f"seconds:{request.stage.value}:{outcome}",
                    time.monotonic() - started,
                )
                pipe.execute()
    except Exception:
        logging.getLogger("aegis.worker").warning(
            "", extra={"event": "worker_metrics_unavailable"}
        )
