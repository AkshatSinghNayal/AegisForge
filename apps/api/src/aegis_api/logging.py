import json
import logging
from contextvars import ContextVar
from datetime import UTC, datetime
from uuid import UUID

correlation_id: ContextVar[str] = ContextVar("correlation_id", default="-")
scan_correlation_id: ContextVar[str] = ContextVar("scan_id", default="-")
job_correlation_id: ContextVar[str] = ContextVar("job_id", default="-")


def safe_id(value: object) -> str:
    try:
        return str(UUID(str(value)))
    except (ValueError, TypeError, AttributeError):
        return "-"


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        # Allowlisted event fields only: never serialize messages, args or exceptions.
        return json.dumps(
            {
                "timestamp": datetime.now(UTC).isoformat(),
                "level": record.levelname,
                "event": getattr(record, "event", "runtime_event"),
                "request_id": correlation_id.get(),
                "scan_id": safe_id(
                    getattr(record, "scan_id", scan_correlation_id.get())
                ),
                "job_id": safe_id(getattr(record, "job_id", job_correlation_id.get())),
                "status_code": getattr(record, "status_code", None),
            }
        )


def configure_logging(level: str) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(handlers=[handler], level=level, force=True)
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "celery"):
        logger = logging.getLogger(name)
        logger.handlers.clear()
        logger.propagate = True
