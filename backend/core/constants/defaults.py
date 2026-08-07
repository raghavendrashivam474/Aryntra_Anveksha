"""
defaults.py
-----------
Default values for the Aryntra framework.

These are framework-level defaults.
Application-specific defaults belong in the application layer.
"""

from __future__ import annotations


class PaginationDefaults:
    """Default values for paginated responses."""

    PAGE: int = 1
    PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100


class TimeoutDefaults:
    """Default timeout values in seconds."""

    CONNECTION: int = 5
    READ: int = 30
    WRITE: int = 30
    IDLE: int = 60


class RetryDefaults:
    """Default retry behaviour."""

    MAX_ATTEMPTS: int = 3
    BACKOFF_FACTOR: float = 0.5
    MAX_BACKOFF: int = 30
