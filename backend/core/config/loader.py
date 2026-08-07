"""
loader.py
---------
Configuration loader — the ONLY module permitted to read environment variables.

Responsibilities:
    - Read all required environment variables
    - Construct and return a validated AppSettings instance
    - Produce meaningful errors when configuration is invalid or missing

Must NOT:
    - Contain business logic
    - Be imported by settings.py or environment.py
    - Read configuration from files directly
      (callers may load .env files before calling load_settings)

Design note — singleton pattern:
    load_settings() constructs a fresh Settings object each call.
    The __init__.py module caches a single instance as `settings`.
    This gives tests the ability to call load_settings() independently
    without being affected by the cached singleton.
"""

from __future__ import annotations

import os

from pydantic import ValidationError

from backend.core.config.settings import AppSettings, Environment


def _read_env(key: str, default: str | None = None) -> str | None:
    """
    Read a single environment variable.

    Centralised here so that every env read is traceable to one module.

    Args:
        key:     Environment variable name.
        default: Fallback value if the variable is absent.

    Returns:
        Stripped string value or None.
    """
    value = os.getenv(key, default)
    return value.strip() if isinstance(value, str) else value


def _parse_bool(value: str | None, fallback: bool = False) -> bool:
    """
    Convert a string environment variable to a boolean.

    Accepted truthy values  : "true", "1", "yes"
    Accepted falsy values   : "false", "0", "no", ""
    Anything else           : returns fallback

    Args:
        value:    Raw string from environment.
        fallback: Value returned when input is unrecognised.

    Returns:
        Parsed boolean.
    """
    if value is None:
        return fallback

    normalised = value.strip().lower()

    if normalised in {"true", "1", "yes"}:
        return True

    if normalised in {"false", "0", "no", ""}:
        return False

    return fallback


def load_settings() -> AppSettings:
    """
    Read environment variables and construct a validated AppSettings instance.

    Environment Variables:
        APP_NAME      (optional) Human-readable application name.
        APP_VERSION   (optional) Semantic version string.
        APP_ENV       (optional) Runtime environment. Default: development.
        APP_DEBUG     (optional) Enable debug mode.   Default: false.
        SECRET_KEY    (required) Application secret key. Minimum 32 characters.

    Returns:
        Fully validated AppSettings instance.

    Raises:
        EnvironmentError:  When a required environment variable is missing.
        ValueError:        When configuration values are semantically invalid.
    """
    secret_key = _read_env("SECRET_KEY")

    if not secret_key:
        raise EnvironmentError(
            "Required environment variable 'SECRET_KEY' is missing or empty. "
            "Set SECRET_KEY to a cryptographically secure string of at least 32 characters."
        )

    raw_environment = _read_env("APP_ENV", Environment.DEVELOPMENT.value)

    valid_environments = [e.value for e in Environment]

    if raw_environment not in valid_environments:
        raise ValueError(
            f"Invalid APP_ENV value: '{raw_environment}'. "
            f"Accepted values are: {valid_environments}"
        )

    environment = Environment(raw_environment)

    raw_debug = _read_env("APP_DEBUG", "false")
    debug = _parse_bool(raw_debug, fallback=False)

    try:
        return AppSettings(
            app_name=_read_env("APP_NAME", "Aryntra Application"),
            app_version=_read_env("APP_VERSION", "0.1.0"),
            environment=environment,
            debug=debug,
            secret_key=secret_key,
        )

    except ValidationError as exc:
        # Re-raise with a clear, actionable message rather than a raw pydantic trace
        errors = "; ".join(
            f"{'.'.join(str(loc) for loc in err['loc'])}: {err['msg']}"
            for err in exc.errors()
        )
        raise ValueError(
            f"Configuration validation failed — {errors}. "
            "Review your environment variables and correct the invalid values."
        ) from exc
