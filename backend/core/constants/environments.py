"""
environments.py
---------------
Environment-related constants for the Aryntra framework.
"""

from __future__ import annotations


class EnvironmentName:
    """String constants for environment names."""

    DEVELOPMENT: str = "development"
    TESTING: str = "testing"
    PRODUCTION: str = "production"

    ALL: tuple[str, ...] = (DEVELOPMENT, TESTING, PRODUCTION)


class LogLevel:
    """String constants for log level names."""

    DEBUG: str = "DEBUG"
    INFO: str = "INFO"
    WARNING: str = "WARNING"
    ERROR: str = "ERROR"
    CRITICAL: str = "CRITICAL"

    ALL: tuple[str, ...] = (DEBUG, INFO, WARNING, ERROR, CRITICAL)
