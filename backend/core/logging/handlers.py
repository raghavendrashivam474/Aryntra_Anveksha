"""
handlers.py
-----------
Log handler factories for the Aryntra framework.

Provides functions that construct configured logging handlers.
Handlers are returned unconfigured with respect to formatters —
the factory (factory.py) is responsible for applying formatters.
"""

from __future__ import annotations

import logging
import logging.handlers
from pathlib import Path


def build_console_handler(level: int = logging.DEBUG) -> logging.StreamHandler:
    """
    Build a console (stdout) log handler.

    Args:
        level: Minimum log level to emit. Default DEBUG.

    Returns:
        Configured StreamHandler writing to stdout.
    """
    handler = logging.StreamHandler()
    handler.setLevel(level)
    return handler


def build_file_handler(
    file_path: str | Path,
    level: int = logging.DEBUG,
    max_bytes: int = 10 * 1024 * 1024,
    backup_count: int = 5,
) -> logging.handlers.RotatingFileHandler:
    """
    Build a rotating file log handler.

    Rotates the log file when it reaches max_bytes.
    Retains backup_count rotated files before deletion.

    Args:
        file_path:    Path to the log file.
        level:        Minimum log level to emit.
        max_bytes:    Maximum file size before rotation. Default 10 MB.
        backup_count: Number of rotated files to retain. Default 5.

    Returns:
        Configured RotatingFileHandler.

    Raises:
        OSError: If the log directory cannot be created or written to.
    """
    log_path = Path(file_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    handler = logging.handlers.RotatingFileHandler(
        filename=log_path,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    handler.setLevel(level)
    return handler
