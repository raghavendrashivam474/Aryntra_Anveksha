"""
environment.py
--------------
Lightweight environment predicate helpers.

Responsibilities:
    - Provide simple, readable boolean checks for the active environment
    - Centralise environment string comparisons

Must NOT:
    - Contain application logic
    - Import Settings directly (avoids circular imports)
    - Read environment variables (the loader owns that responsibility)

Usage:
    from backend.core.config.environment import is_production

    if is_production():
        ...
"""

from __future__ import annotations

import os

from backend.core.config.settings import Environment


def _current_environment() -> str:
    """
    Read the raw APP_ENV variable.

    This is the ONE permitted environment read in this module.
    All other modules should obtain the environment via the Settings object,
    not by calling os.getenv directly.

    Returns:
        Lowercase environment string.  Defaults to "development".
    """
    return os.getenv("APP_ENV", Environment.DEVELOPMENT.value).strip().lower()


def is_development() -> bool:
    """Return True when the active environment is development."""
    return _current_environment() == Environment.DEVELOPMENT.value


def is_testing() -> bool:
    """Return True when the active environment is testing."""
    return _current_environment() == Environment.TESTING.value


def is_production() -> bool:
    """Return True when the active environment is production."""
    return _current_environment() == Environment.PRODUCTION.value


def current_environment() -> Environment:
    """
    Return the active environment as a typed Environment enum member.

    Raises:
        ValueError: If APP_ENV contains an unrecognised value.
    """
    raw = _current_environment()

    try:
        return Environment(raw)
    except ValueError:
        valid = [e.value for e in Environment]
        raise ValueError(
            f"Unrecognised APP_ENV value: '{raw}'. "
            f"Valid options are: {valid}"
        )
