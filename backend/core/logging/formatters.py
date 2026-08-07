"""
formatters.py
-------------
Log formatters for the Aryntra framework.

Provides:
    - PlainFormatter  : Human-readable format for development
    - StructuredFormatter : JSON format for production and log aggregators
"""

from __future__ import annotations

import json
import logging
import traceback
from datetime import datetime, timezone


class PlainFormatter(logging.Formatter):
    """
    Human-readable log formatter for development environments.

    Output format:
        2024-01-15 12:34:56 [INFO    ] module_name: Log message

    Args:
        include_timestamp: Include timestamp in output. Default True.
    """

    FORMAT = "{asctime} [{levelname:<8}] {name}: {message}"
    DATEFMT = "%Y-%m-%d %H:%M:%S"

    def __init__(self, include_timestamp: bool = True) -> None:
        fmt = self.FORMAT if include_timestamp else "[{levelname:<8}] {name}: {message}"
        super().__init__(fmt=fmt, datefmt=self.DATEFMT, style="{")


class StructuredFormatter(logging.Formatter):
    """
    JSON log formatter for production environments and log aggregators.

    Each log record is emitted as a single-line JSON object.

    Output format:
        {"timestamp": "...", "level": "INFO", "logger": "...", "message": "...", "extra": {}}

    Exceptions are included as structured fields rather than raw tracebacks.
    """

    def format(self, record: logging.LogRecord) -> str:
        payload: dict = {
            "timestamp": datetime.fromtimestamp(
                record.created, tz=timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        if record.exc_info:
            payload["exception"] = {
                "type": record.exc_info[0].__name__ if record.exc_info[0] else None,
                "message": str(record.exc_info[1]) if record.exc_info[1] else None,
                "traceback": traceback.format_exception(*record.exc_info),
            }

        # Include any extra fields passed via the extra={} kwarg
        standard_keys = {
            "name", "msg", "args", "levelname", "levelno",
            "pathname", "filename", "module", "exc_info",
            "exc_text", "stack_info", "lineno", "funcName",
            "created", "msecs", "relativeCreated", "thread",
            "threadName", "processName", "process", "message",
            "taskName",
        }

        extra = {
            key: value
            for key, value in record.__dict__.items()
            if key not in standard_keys
        }

        if extra:
            payload["extra"] = extra

        return json.dumps(payload, default=str)
