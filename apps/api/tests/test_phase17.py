"""Phase 17 regression cases. Execution deferred at the user's request."""

import asyncio
import hashlib
import json
import logging
from uuid import uuid4

import httpx
import pytest
from fastapi import FastAPI, HTTPException

from aegis_api.conventions import APIError
from aegis_api.lifecycle import drain
from aegis_api.logging import JsonFormatter
from aegis_api.reporting import download_chunks, verified_download
from aegis_api.resilience import CircuitOpen, Circuits
from aegis_api.telemetry import HTTPMetrics, Telemetry


def test_circuit_opens_without_repeating_calls_and_recovers(monkeypatch):
    clock = [10.0]
    monkeypatch.setattr("aegis_api.resilience.time.monotonic", lambda: clock[0])
    circuit = Circuits(threshold=2, cooldown=5)
    for _ in range(2):
        with pytest.raises(OSError), circuit.guard("github", "destination-one"):
            raise OSError("secret-canary")
    with (
        pytest.raises(CircuitOpen) as error,
        circuit.guard("github", "destination-one"),
    ):
        pytest.fail("Open circuit must not execute the provider")
    assert error.value.retry_after == 5 and "secret-canary" not in str(error.value)
    with circuit.guard("github", "destination-two"):
        pass  # Another destination does not share this failure state.
    clock[0] += 6
    with circuit.guard("github", "destination-one"):
        with pytest.raises(CircuitOpen), circuit.guard("github", "destination-one"):
            pytest.fail("Only one half-open probe may run")
    with circuit.guard("github", "destination-one"):
        pass


def test_failed_half_open_probe_reopens(monkeypatch):
    clock = [10.0]
    monkeypatch.setattr("aegis_api.resilience.time.monotonic", lambda: clock[0])
    circuit = Circuits(threshold=1, cooldown=2)
    with pytest.raises(ValueError), circuit.guard("s3"):
        raise ValueError("synthetic")
    clock[0] += 3
    with pytest.raises(ValueError), circuit.guard("s3"):
        raise ValueError("synthetic")
    with pytest.raises(CircuitOpen), circuit.guard("s3"):
        pytest.fail("Failed probe must reopen")


async def test_cancelled_probe_is_released_without_false_success():
    circuit = Circuits(threshold=1, cooldown=0)
    with pytest.raises(ValueError), circuit.guard("email"):
        raise ValueError("synthetic")
    with pytest.raises(asyncio.CancelledError), circuit.guard("email"):
        raise asyncio.CancelledError()
    with circuit.guard("email"):
        pass


def test_circuit_registry_is_bounded_and_closed_entries_can_be_evicted():
    circuit = Circuits()
    for index in range(600):
        with circuit.guard("webhook", str(index)):
            pass
    assert len(circuit.states) == 512


async def test_http_metrics_include_errors_and_never_request_values():
    metrics = Telemetry()
    app = FastAPI()

    @app.get("/api/items/{item_id}")
    async def item(item_id: str):
        raise HTTPException(429, "synthetic")

    app.add_middleware(HTTPMetrics, metrics=metrics)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app), base_url="http://test"
    ) as client:
        response = await client.get(
            "/api/items/SECRET_CANARY?token=SECRET_CANARY",
            headers={
                "Authorization": "Bearer SECRET_CANARY",
                "X-Forwarded-For": "192.0.2.99",
            },
        )
        assert response.status_code == 429
        assert (await client.get("/SECRET_CANARY")).status_code == 404
    output = metrics.render()
    assert 'route="/api/items/{item_id}"' in output and 'status_class="4xx"' in output
    assert 'route="unmatched"' in output
    assert "SECRET_CANARY" not in output and "192.0.2.99" not in output
    assert metrics.inflight == 0


async def test_http_metrics_count_stream_connect_once():
    from fastapi.responses import StreamingResponse

    metrics, app = Telemetry(), FastAPI()

    @app.get("/api/events")
    async def stream():
        return StreamingResponse(
            iter([b"data: synthetic\n\n"] * 100), media_type="text/event-stream"
        )

    app.add_middleware(HTTPMetrics, metrics=metrics)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app), base_url="http://test"
    ) as client:
        assert (await client.get("/api/events")).status_code == 200
    assert metrics.requests[("/api/events", "GET", "2xx")] == 1
    assert metrics.inflight == 0


def test_metric_series_bounded_and_no_unknown_providers():
    metrics = Telemetry()
    for index in range(700):
        metrics.observe_http("/api/route" + str(index), "GET", 200, 0.05)
    assert len(metrics.latency) <= 513
    with pytest.raises(ValueError):
        metrics.observe_provider("SECRET_CANARY", "success", 1)


def test_logs_accept_only_uuid_correlation_and_drop_message_payloads():
    identity = uuid4()
    record = logging.LogRecord("test", logging.ERROR, "", 0, "SECRET_CANARY", (), None)
    record.scan_id = str(identity)
    record.job_id = "SECRET_CANARY"
    output = JsonFormatter().format(record)
    assert json.loads(output)["scan_id"] == str(identity)
    assert json.loads(output)["job_id"] == "-"
    assert "SECRET_CANARY" not in output


def test_download_snapshot_streams_verified_bytes_despite_source_change(tmp_path):
    content = b"synthetic report" * 10000
    path = tmp_path / "report.json"
    path.write_bytes(content)
    snapshot = verified_download(
        path, hashlib.sha256(content).hexdigest(), len(content)
    )
    path.write_bytes(b"replacement")
    chunks = list(download_chunks(snapshot))
    assert b"".join(chunks) == content and max(map(len, chunks)) <= 65536
    assert snapshot.closed


@pytest.mark.parametrize(
    "maximum,digest,status", [(1, "0" * 64, 413), (100, "0" * 64, 409)]
)
def test_download_fails_before_any_bytes_on_size_or_integrity_error(
    tmp_path, maximum, digest, status
):
    path = tmp_path / "report.json"
    path.write_bytes(b"synthetic")
    with pytest.raises(APIError) as error:
        verified_download(path, digest, maximum)
    assert error.value.status == status


async def test_shutdown_allows_current_transaction_boundary_to_finish():
    stop, committed = asyncio.Event(), []

    async def job():
        await stop.wait()
        committed.append(True)

    await drain([asyncio.create_task(job())], stop, 1)
    assert committed == [True]


async def test_shutdown_cancels_stuck_work_after_deadline():
    stop, cancelled = asyncio.Event(), []

    async def stuck():
        try:
            await asyncio.Event().wait()
        finally:
            cancelled.append(True)

    task = asyncio.create_task(stuck())
    await asyncio.sleep(0)
    await drain([task], stop, 0.01)
    assert task.cancelled() and cancelled == [True]


async def test_collector_outage_is_unknown_without_leaking_exception_text():
    from types import SimpleNamespace
    from unittest.mock import AsyncMock, Mock

    from aegis_api.operational_metrics import sample

    sessions = Mock(side_effect=OSError("SECRET_CANARY"))
    redis = SimpleNamespace(llen=AsyncMock(side_effect=OSError("SECRET_CANARY")))
    config = SimpleNamespace(
        dependency_timeout_seconds=1,
        ai_provider="none",
        smtp_host="",
        report_storage="local",
        scanner_provider="none",
    )
    output = await sample(sessions, redis, config)
    assert "aegis_database_up 0" in output and "aegis_broker_up 0" in output
    assert 'aegis_queue_depth{queue="celery"} NaN' in output
    assert "SECRET_CANARY" not in output


async def test_cancelled_download_preparation_eventually_closes_snapshot(tmp_path):
    from aegis_api.reporting import close_cancelled_snapshot

    path = tmp_path / "report.json"
    data = b"synthetic"
    path.write_bytes(data)
    snapshot = verified_download(path, hashlib.sha256(data).hexdigest(), 100)

    async def prepared():
        return snapshot

    task = asyncio.create_task(prepared())
    await task
    close_cancelled_snapshot(task)
    assert snapshot.closed
