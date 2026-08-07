"""
settings.py
-----------
Central configuration model for the Aryntra framework.

Responsibilities:
    - Define the Settings data class
    - Enforce strong typing and default values
    - Validate configuration structure

Must NOT:
    - Read environment variables directly
    - Perform file I/O
    - Import any business or infrastructure modules
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, field_validator


class Environment(str, Enum):
    """
    Supported runtime environments.

    Using (str, Enum) allows direct string comparison and JSON serialisation
    without additional conversion steps.
    """

    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"


class AppSettings(BaseModel):
    """
    Immutable, fully-typed application configuration model.

    All fields are either:
        - Required (no default)  → missing value raises ValidationError
        - Optional (has default) → safe to omit

    This class contains zero I/O.  A loader is responsible for constructing it.

    Attributes:
        app_name:    Human-readable application identifier.
        app_version: Semantic version string (e.g. "1.0.0").
        environment: Active runtime environment.
        debug:       Enables verbose output. Must be False in production.
        secret_key:  Application secret. Required. No default.
    """

    app_name: str = Field(
        default="Aryntra Application",
        min_length=1,
        description="Human-readable application name.",
    )

    app_version: str = Field(
        default="0.1.0",
        pattern=r"^\d+\.\d+\.\d+$",
        description="Semantic version string.",
    )

    environment: Environment = Field(
        default=Environment.DEVELOPMENT,
        description="Active runtime environment.",
    )

    debug: bool = Field(
        default=False,
        description="Enables verbose debug output. Must be False in production.",
    )

    secret_key: str = Field(
        ...,                        # ... means REQUIRED — no default
        min_length=32,
        description="Application secret key. Minimum 32 characters.",
    )

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------

    @field_validator("debug", mode="after")
    @classmethod
    def debug_must_be_disabled_in_production(
        cls,
        debug: bool,
        info: any,
    ) -> bool:
        """
        Prevent debug mode from being enabled in production.

        This is a safety guard.  A misconfigured deployment cannot
        accidentally expose debug information.
        """
        environment = (info.data or {}).get("environment")

        if environment == Environment.PRODUCTION and debug:
            raise ValueError(
                "DEBUG must be False in production environments. "
                "Set APP_DEBUG=false or APP_ENV=development."
            )

        return debug

    @field_validator("secret_key", mode="before")
    @classmethod
    def secret_key_must_not_be_placeholder(cls, value: str) -> str:
        """
        Reject known placeholder values that indicate misconfiguration.
        """
        forbidden = {
            "changeme",
            "secret",
            "your-secret-key",
            "replace-me",
            "placeholder",
        }

        if isinstance(value, str) and value.strip().lower() in forbidden:
            raise ValueError(
                f"SECRET_KEY contains a known placeholder value: '{value}'. "
                "Provide a unique, cryptographically secure secret key."
            )

        return value

    model_config = {
        # Prevent accidental mutation after construction
        "frozen": True,
        # Reject unexpected fields — enforces schema discipline
        "extra": "forbid",
    }
