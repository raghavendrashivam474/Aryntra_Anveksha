"""
backend.core.config
-------------------
Public configuration API for the Aryntra framework.

Usage:
    from backend.core.config import settings

    print(settings.app_name)
    print(settings.environment)

Design — Lazy Singleton:
    The `settings` object is NOT constructed at import time.
    It is constructed on first access via the module-level __getattr__.

    This means:
        - Tests can set environment variables before settings loads
        - Import errors are not caused by missing environment variables
        - The application still fails fast on first actual access
          if configuration is invalid
"""

from __future__ import annotations

from backend.core.config.environment import (
    current_environment,
    is_development,
    is_production,
    is_testing,
)
from backend.core.config.loader import load_settings
from backend.core.config.settings import AppSettings, Environment

# ---------------------------------------------------------------------------
# Lazy singleton
#
# _settings holds the cached instance after first load.
# None means it has not been loaded yet.
# ---------------------------------------------------------------------------
_settings: AppSettings | None = None


def _get_settings() -> AppSettings:
    """
    Load and cache the settings instance.

    Called automatically by __getattr__ when `settings` is accessed.
    Subsequent accesses return the cached instance.

    Raises:
        EnvironmentError: If SECRET_KEY is missing.
        ValueError:       If any configuration value is invalid.
    """
    global _settings

    if _settings is None:
        _settings = load_settings()

    return _settings


def __getattr__(name: str) -> object:
    """
    Module-level __getattr__ — called when a name is not found normally.

    This is the standard Python mechanism for lazy module attributes.
    When any code writes:

        from backend.core.config import settings

    Python resolves `settings` through this function on first access.
    """
    if name == "settings":
        return _get_settings()

    raise AttributeError(f"module 'backend.core.config' has no attribute '{name}'")


__all__ = [
    # Primary public API
    "settings",
    # Types
    "AppSettings",
    "Environment",
    # Loader — exposed for testing
    "load_settings",
    # Environment helpers
    "is_development",
    "is_testing",
    "is_production",
    "current_environment",
]
