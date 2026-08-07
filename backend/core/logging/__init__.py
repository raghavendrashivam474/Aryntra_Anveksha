"""
backend.core.logging
--------------------
Public logging API for the Aryntra framework.

Usage:
    from backend.core.logging import get_logger

    logger = get_logger(__name__)
    logger.info("Ready.")

For structured (JSON) output:
    logger = get_logger(__name__, structured=True)

For file output:
    logger = get_logger(__name__, log_file="logs/app.log")

For test code that should suppress output:
    from backend.core.logging import get_null_logger
    logger = get_null_logger(__name__)
"""

from __future__ import annotations

from backend.core.logging.factory import get_logger, get_null_logger
from backend.core.logging.formatters import PlainFormatter, StructuredFormatter
from backend.core.logging.handlers import build_console_handler, build_file_handler

__all__ = [
    "get_logger",
    "get_null_logger",
    "PlainFormatter",
    "StructuredFormatter",
    "build_console_handler",
    "build_file_handler",
]
