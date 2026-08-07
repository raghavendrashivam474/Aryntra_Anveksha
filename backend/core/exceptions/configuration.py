"""
configuration.py
----------------
Configuration exceptions for the Aryntra framework.

Raised when the application cannot be correctly configured.

Examples:
    - A required environment variable is absent
    - A configuration value fails validation
    - An incompatible combination of settings is detected
"""

from __future__ import annotations

from backend.core.exceptions.base import AryntraError


class ConfigurationError(AryntraError):
    """
    Raised when application configuration is invalid or incomplete.

    Example:
        raise ConfigurationError(
            message="SECRET_KEY must be at least 32 characters.",
            key="SECRET_KEY",
        )
    """

    def __init__(
        self,
        message: str,
        key: str | None = None,
        code: str | None = None,
        detail: dict | None = None,
    ) -> None:
        super().__init__(message=message, code=code, detail=detail)
        self.key: str | None = key

    def to_dict(self) -> dict:
        base = super().to_dict()
        base["key"] = self.key
        return base


class MissingConfigurationError(ConfigurationError):
    """
    Raised when a required configuration key is absent.

    Example:
        raise MissingConfigurationError(key="SECRET_KEY")
    """

    def __init__(
        self,
        key: str,
        message: str | None = None,
        detail: dict | None = None,
    ) -> None:
        super().__init__(
            message=message or f"Required configuration key '{key}' is missing.",
            key=key,
            code="MISSING_CONFIGURATION",
            detail=detail,
        )


class InvalidConfigurationError(ConfigurationError):
    """
    Raised when a configuration key is present but its value is unacceptable.

    Example:
        raise InvalidConfigurationError(
            key="APP_ENV",
            value="staging",
            reason="Accepted values are: development, testing, production.",
        )
    """

    def __init__(
        self,
        key: str,
        value: object = None,
        reason: str | None = None,
        detail: dict | None = None,
    ) -> None:
        reason_text = reason or f"Configuration key '{key}' has an invalid value: '{value}'."

        super().__init__(
            message=reason_text,
            key=key,
            code="INVALID_CONFIGURATION",
            detail=detail or {"value": str(value)},
        )

        self.value = value
