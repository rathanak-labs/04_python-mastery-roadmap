"""Small structured-logging setup using only the Python standard library."""

from datetime import datetime, timezone
import json
import logging


class JsonLogFormatter(logging.Formatter):
    """Emit stable JSON fields and only explicitly approved contextual values."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        request_id = getattr(record, "request_id", None)
        status_code = getattr(record, "status_code", None)
        if request_id is not None:
            payload["request_id"] = request_id
        if status_code is not None:
            payload["status_code"] = status_code
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def configure_logging(level_name: str) -> None:
    """Configure one JSON stream handler at process startup."""
    level = getattr(logging, level_name.upper(), None)
    if not isinstance(level, int):
        raise ValueError("unsupported logging level")
    handler = logging.StreamHandler()
    handler.setFormatter(JsonLogFormatter())
    logging.basicConfig(level=level, handlers=[handler], force=True)
