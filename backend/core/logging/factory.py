"""
factory.py
----------
Logger factory for the Aryntra framework.

Responsibilities:
    - Create and configure named loggers
    - Apply appropriate formatters per environment
    - Attach console and optional file handlers
    - Prevent duplicate handler registration

This is the only module consuming code should interact with
when acquiring a logger.

Usage:
    from backend.core.logging import get_logger

    logger = get_logger(__name__)
    logger.info("Application started.")
"""

from __future__ import annotations

import logging
from pathlib import Path

from backend.core.logging.formatters import PlainFormatter, StructuredFormatter
from backend.core.logging.handlers import build_console_handler, build_file_handler


def get_logger(
    name: str,
    level: int = logging.DEBUG,
    structured: bool = False,
    log_file: str | Path | None = None,
) -> logging.Logger:
    """
    Retrieve or create a named logger with appropriate handlers.

    Calling get_logger with the same name multiple times returns
    the same logger without adding duplicate handlers.

    Args:
        name:       Logger name. Convention: pass __name__ from the caller.
        level:      Minimum log level. Default DEBUG.
        structured: Use JSON formatter (True) or plain text (False).
        log_file:   Optional path for file output.

    Returns:
        Configured logging.Logger instance.

    Example:
        logger = get_logger(__name__, structured=True)
        logger.info("Ready.", extra={"version": "1.0.0"})
    """
    logger = logging.getLogger(name)

    # Guard — do not add handlers if the logger already has them.
    # This prevents duplicate log lines when get_logger is called
    # multiple times with the same name.
    if logger.handlers:
        return logger

    logger.setLevel(level)

    formatter = StructuredFormatter() if structured else PlainFormatter()

    console = build_console_handler(level=level)
    console.setFormatter(formatter)
    logger.addHandler(console)

    if log_file is not None:
        file_handler = build_file_handler(file_path=log_file, level=level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    # Prevent log records propagating to the root logger
    # which avoids duplicate output when the root logger is also configured.
    logger.propagate = False

    return logger


def get_null_logger(name: str) -> logging.Logger:
    """
    Return a logger that discards all output.

    Intended for use in tests where log output is undesirable
    but code under test requires a logger.

    Args:
        name: Logger name.

    Returns:
        Logger with a NullHandler attached.
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.addHandler(logging.NullHandler())
    logger.propagate = False

    return logger
