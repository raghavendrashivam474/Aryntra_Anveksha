"""
test_logging.py
---------------
Unit tests for backend.core.logging
"""

from __future__ import annotations

import json
import logging
import logging.handlers
import tempfile
from pathlib import Path

import pytest

from backend.core.logging import (
    PlainFormatter,
    StructuredFormatter,
    build_console_handler,
    build_file_handler,
    get_logger,
    get_null_logger,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_record(
    message: str = "Test message.",
    level: int = logging.INFO,
    name: str = "test.logger",
) -> logging.LogRecord:
    """Create a minimal LogRecord for formatter testing."""
    record = logging.LogRecord(
        name=name,
        level=level,
        pathname=__file__,
        lineno=1,
        msg=message,
        args=(),
        exc_info=None,
    )
    return record


def fresh_logger_name(base: str = "test") -> str:
    """Generate a unique logger name to avoid handler bleed between tests."""
    import uuid
    return f"{base}.{uuid.uuid4().hex}"


# ---------------------------------------------------------------------------
# PlainFormatter
# ---------------------------------------------------------------------------

class TestPlainFormatter:

    def test_output_contains_message(self):
        formatter = PlainFormatter()
        record = make_record("Hello world.")
        output = formatter.format(record)
        assert "Hello world." in output

    def test_output_contains_level(self):
        formatter = PlainFormatter()
        record = make_record(level=logging.WARNING)
        output = formatter.format(record)
        assert "WARNING" in output

    def test_output_contains_logger_name(self):
        formatter = PlainFormatter()
        record = make_record(name="my.module")
        output = formatter.format(record)
        assert "my.module" in output

    def test_output_contains_timestamp_by_default(self):
        formatter = PlainFormatter()
        record = make_record()
        output = formatter.format(record)
        # Timestamp format: YYYY-MM-DD
        import re
        assert re.search(r"\d{4}-\d{2}-\d{2}", output)

    def test_output_without_timestamp(self):
        formatter = PlainFormatter(include_timestamp=False)
        record = make_record()
        output = formatter.format(record)
        import re
        assert not re.search(r"\d{4}-\d{2}-\d{2}", output)


# ---------------------------------------------------------------------------
# StructuredFormatter
# ---------------------------------------------------------------------------

class TestStructuredFormatter:

    def test_output_is_valid_json(self):
        formatter = StructuredFormatter()
        record = make_record("Hello.")
        output = formatter.format(record)
        parsed = json.loads(output)
        assert isinstance(parsed, dict)

    def test_output_contains_required_fields(self):
        formatter = StructuredFormatter()
        record = make_record("Hello.")
        parsed = json.loads(formatter.format(record))
        for field in ("timestamp", "level", "logger", "message"):
            assert field in parsed, f"Missing field: {field}"

    def test_message_field(self):
        formatter = StructuredFormatter()
        record = make_record("Specific message.")
        parsed = json.loads(formatter.format(record))
        assert parsed["message"] == "Specific message."

    def test_level_field(self):
        formatter = StructuredFormatter()
        record = make_record(level=logging.ERROR)
        parsed = json.loads(formatter.format(record))
        assert parsed["level"] == "ERROR"

    def test_exception_included_when_present(self):
        formatter = StructuredFormatter()
        try:
            raise ValueError("test error")
        except ValueError:
            import sys
            record = make_record("Error occurred.")
            record.exc_info = sys.exc_info()
            parsed = json.loads(formatter.format(record))
            assert "exception" in parsed
            assert parsed["exception"]["type"] == "ValueError"

    def test_extra_fields_included(self):
        formatter = StructuredFormatter()
        record = make_record("Message.")
        record.request_id = "req_abc123"
        parsed = json.loads(formatter.format(record))
        assert "extra" in parsed
        assert parsed["extra"]["request_id"] == "req_abc123"


# ---------------------------------------------------------------------------
# build_console_handler
# ---------------------------------------------------------------------------

class TestBuildConsoleHandler:

    def test_returns_stream_handler(self):
        handler = build_console_handler()
        assert isinstance(handler, logging.StreamHandler)

    def test_default_level_is_debug(self):
        handler = build_console_handler()
        assert handler.level == logging.DEBUG

    def test_custom_level(self):
        handler = build_console_handler(level=logging.WARNING)
        assert handler.level == logging.WARNING


# ---------------------------------------------------------------------------
# build_file_handler
# ---------------------------------------------------------------------------

class TestBuildFileHandler:

    def test_returns_rotating_file_handler(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "test.log"
            handler = build_file_handler(file_path=path)
            assert isinstance(handler, logging.handlers.RotatingFileHandler)
            handler.close()

    def test_creates_parent_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "subdir" / "app.log"
            handler = build_file_handler(file_path=path)
            assert path.parent.exists()
            handler.close()

    def test_custom_level(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "test.log"
            handler = build_file_handler(file_path=path, level=logging.ERROR)
            assert handler.level == logging.ERROR
            handler.close()

    def test_log_file_written(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "test.log"
            handler = build_file_handler(file_path=path)
            handler.setFormatter(PlainFormatter())

            record = make_record("File log entry.")
            handler.emit(record)
            handler.close()

            content = path.read_text(encoding="utf-8")
            assert "File log entry." in content


# ---------------------------------------------------------------------------
# get_logger
# ---------------------------------------------------------------------------

class TestGetLogger:

    def test_returns_logger_instance(self):
        logger = get_logger(fresh_logger_name())
        assert isinstance(logger, logging.Logger)

    def test_same_name_returns_same_instance(self):
        name = fresh_logger_name()
        first = get_logger(name)
        second = get_logger(name)
        assert first is second

    def test_no_duplicate_handlers_on_repeated_calls(self):
        name = fresh_logger_name()
        get_logger(name)
        get_logger(name)
        logger = logging.getLogger(name)
        assert len(logger.handlers) == 1

    def test_propagate_is_false(self):
        name = fresh_logger_name()
        logger = get_logger(name)
        assert logger.propagate is False

    def test_with_structured_formatter(self):
        name = fresh_logger_name()
        logger = get_logger(name, structured=True)
        handler = logger.handlers[0]
        assert isinstance(handler.formatter, StructuredFormatter)

    def test_with_plain_formatter(self):
        name = fresh_logger_name()
        logger = get_logger(name, structured=False)
        handler = logger.handlers[0]
        assert isinstance(handler.formatter, PlainFormatter)

    def test_with_file_output(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "app.log"
            name = fresh_logger_name()
            logger = get_logger(name, log_file=path)
            assert len(logger.handlers) == 2
            for handler in logger.handlers:
                handler.close()

    def test_custom_level(self):
        name = fresh_logger_name()
        logger = get_logger(name, level=logging.WARNING)
        assert logger.level == logging.WARNING


# ---------------------------------------------------------------------------
# get_null_logger
# ---------------------------------------------------------------------------

class TestGetNullLogger:

    def test_returns_logger_instance(self):
        logger = get_null_logger(fresh_logger_name())
        assert isinstance(logger, logging.Logger)

    def test_has_null_handler(self):
        logger = get_null_logger(fresh_logger_name())
        assert any(isinstance(h, logging.NullHandler) for h in logger.handlers)

    def test_propagate_is_false(self):
        logger = get_null_logger(fresh_logger_name())
        assert logger.propagate is False

    def test_accepts_log_calls_without_output(self):
        logger = get_null_logger(fresh_logger_name())
        logger.info("This should not raise.")
        logger.error("Neither should this.")
