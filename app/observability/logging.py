"""Structured JSON logging with common secret redaction."""

import json
import logging
import re
from datetime import UTC, datetime

_SENSITIVE = re.compile(
    r"(?i)(api[_-]?key|password|authorization|access[_-]?token|secret)(\s*[:=]\s*)([^\s,;]+)"
)


def redact(value: str) -> str:
    return _SENSITIVE.sub(r"\1\2[REDACTED]", value)


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        message = redact(record.getMessage())
        payload = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "module": record.name,
            "request_id": getattr(record, "request_id", None),
            "event": message,
        }
        if record.exc_info:
            payload["error"] = redact(self.formatException(record.exc_info))
        return json.dumps(payload)


def configure_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level.upper())
