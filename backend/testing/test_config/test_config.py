"""
test_config.py
--------------
Unit tests for backend.core.config

Each test runs with:
    - SECRET_KEY set to VALID_SECRET       (from conftest.base_environment)
    - APP_ENV set to "testing"             (from conftest.base_environment)
    - Singleton reset before and after     (from conftest.reset_config_singleton)

Tests override environment variables using monkeypatch as needed.
"""

from __future__ import annotations

import pytest

from backend.core.config.settings import AppSettings, Environment
from backend.core.config.loader import load_settings
from backend.core.config.environment import (
    is_development,
    is_testing,
    is_production,
    current_environment,
)


VALID_SECRET = "a-sufficiently-long-secret-key-for-testing-purposes"


def make_settings(**overrides) -> AppSettings:
    """Construct a valid AppSettings with safe defaults."""
    defaults = {
        "app_name": "Test Application",
        "app_version": "1.0.0",
        "environment": Environment.DEVELOPMENT,
        "debug": False,
        "secret_key": VALID_SECRET,
    }
    defaults.update(overrides)
    return AppSettings(**defaults)


# ---------------------------------------------------------------------------
# AppSettings — valid construction
# ---------------------------------------------------------------------------

class TestAppSettingsValidConstruction:

    def test_constructs_with_all_fields(self):
        s = make_settings()
        assert s.app_name == "Test Application"
        assert s.app_version == "1.0.0"
        assert s.environment == Environment.DEVELOPMENT
        assert s.debug is False
        assert s.secret_key == VALID_SECRET

    def test_default_app_name(self):
        s = AppSettings(secret_key=VALID_SECRET)
        assert s.app_name == "Aryntra Application"

    def test_default_version(self):
        s = AppSettings(secret_key=VALID_SECRET)
        assert s.app_version == "0.1.0"

    def test_default_environment_is_development(self):
        s = AppSettings(secret_key=VALID_SECRET)
        assert s.environment == Environment.DEVELOPMENT

    def test_default_debug_is_false(self):
        s = AppSettings(secret_key=VALID_SECRET)
        assert s.debug is False

    def test_production_environment_accepted(self):
        s = make_settings(environment=Environment.PRODUCTION)
        assert s.environment == Environment.PRODUCTION

    def test_testing_environment_accepted(self):
        s = make_settings(environment=Environment.TESTING)
        assert s.environment == Environment.TESTING


# ---------------------------------------------------------------------------
# AppSettings — validation failures
# ---------------------------------------------------------------------------

class TestAppSettingsValidationFailures:

    def test_secret_key_is_required(self):
        with pytest.raises(Exception):
            AppSettings()

    def test_secret_key_minimum_length(self):
        with pytest.raises(Exception):
            AppSettings(secret_key="tooshort")

    def test_secret_key_placeholder_rejected(self):
        with pytest.raises(Exception):
            make_settings(secret_key="changeme")

    def test_debug_true_in_production_rejected(self):
        with pytest.raises(Exception):
            make_settings(environment=Environment.PRODUCTION, debug=True)

    def test_invalid_version_format_rejected(self):
        with pytest.raises(Exception):
            make_settings(app_version="version-one")

    def test_empty_app_name_rejected(self):
        with pytest.raises(Exception):
            make_settings(app_name="")

    def test_unknown_fields_rejected(self):
        with pytest.raises(Exception):
            AppSettings(secret_key=VALID_SECRET, unknown_field="oops")

    def test_settings_are_immutable(self):
        s = make_settings()
        with pytest.raises(Exception):
            s.app_name = "Modified"


# ---------------------------------------------------------------------------
# load_settings()
# ---------------------------------------------------------------------------

class TestLoadSettings:

    def test_loads_from_environment(self, monkeypatch):
        monkeypatch.setenv("SECRET_KEY", VALID_SECRET)
        monkeypatch.setenv("APP_NAME", "Env App")
        monkeypatch.setenv("APP_ENV", "testing")
        monkeypatch.setenv("APP_DEBUG", "false")
        monkeypatch.setenv("APP_VERSION", "2.0.0")

        s = load_settings()

        assert s.app_name == "Env App"
        assert s.environment == Environment.TESTING
        assert s.debug is False
        assert s.secret_key == VALID_SECRET
        assert s.app_version == "2.0.0"

    def test_missing_secret_key_raises_environment_error(self, monkeypatch):
        monkeypatch.delenv("SECRET_KEY", raising=False)

        with pytest.raises(EnvironmentError, match="SECRET_KEY"):
            load_settings()

    def test_invalid_app_env_raises_value_error(self, monkeypatch):
        monkeypatch.setenv("SECRET_KEY", VALID_SECRET)
        monkeypatch.setenv("APP_ENV", "staging")

        with pytest.raises(ValueError, match="APP_ENV"):
            load_settings()

    def test_debug_true_string_parsed_correctly(self, monkeypatch):
        monkeypatch.setenv("SECRET_KEY", VALID_SECRET)
        monkeypatch.setenv("APP_ENV", "development")
        monkeypatch.setenv("APP_DEBUG", "true")

        s = load_settings()
        assert s.debug is True

    def test_debug_yes_string_parsed_correctly(self, monkeypatch):
        monkeypatch.setenv("SECRET_KEY", VALID_SECRET)
        monkeypatch.setenv("APP_ENV", "development")
        monkeypatch.setenv("APP_DEBUG", "yes")

        s = load_settings()
        assert s.debug is True

    def test_defaults_applied_when_optional_vars_absent(self, monkeypatch):
        monkeypatch.setenv("SECRET_KEY", VALID_SECRET)
        monkeypatch.setenv("APP_ENV", "development")
        monkeypatch.delenv("APP_NAME", raising=False)
        monkeypatch.delenv("APP_DEBUG", raising=False)

        s = load_settings()

        assert s.app_name == "Aryntra Application"
        assert s.environment == Environment.DEVELOPMENT
        assert s.debug is False

    def test_returns_app_settings_instance(self, monkeypatch):
        monkeypatch.setenv("SECRET_KEY", VALID_SECRET)
        s = load_settings()
        assert isinstance(s, AppSettings)


# ---------------------------------------------------------------------------
# environment.py helpers
# ---------------------------------------------------------------------------

class TestEnvironmentHelpers:

    def test_is_development_true(self, monkeypatch):
        monkeypatch.setenv("APP_ENV", "development")
        assert is_development() is True
        assert is_testing() is False
        assert is_production() is False

    def test_is_testing_true(self, monkeypatch):
        monkeypatch.setenv("APP_ENV", "testing")
        assert is_testing() is True
        assert is_development() is False
        assert is_production() is False

    def test_is_production_true(self, monkeypatch):
        monkeypatch.setenv("APP_ENV", "production")
        assert is_production() is True
        assert is_development() is False
        assert is_testing() is False

    def test_current_environment_returns_enum(self, monkeypatch):
        monkeypatch.setenv("APP_ENV", "testing")
        assert current_environment() == Environment.TESTING

    def test_current_environment_invalid_raises(self, monkeypatch):
        monkeypatch.setenv("APP_ENV", "unknown")
        with pytest.raises(ValueError, match="APP_ENV"):
            current_environment()

    def test_default_is_development_when_unset(self, monkeypatch):
        monkeypatch.delenv("APP_ENV", raising=False)
        assert is_development() is True


# ---------------------------------------------------------------------------
# Singleton behaviour
# ---------------------------------------------------------------------------

class TestSingletonBehaviour:

    def test_singleton_returns_same_instance(self, monkeypatch):
        """Accessing settings twice returns the same object."""
        import backend.core.config as config_module

        monkeypatch.setenv("SECRET_KEY", VALID_SECRET)
        monkeypatch.setenv("APP_ENV", "testing")

        first = config_module._get_settings()
        second = config_module._get_settings()

        assert first is second

    def test_singleton_reset_allows_reload(self, monkeypatch):
        """After reset, new environment values are picked up."""
        import backend.core.config as config_module

        monkeypatch.setenv("SECRET_KEY", VALID_SECRET)
        monkeypatch.setenv("APP_NAME", "First App")
        monkeypatch.setenv("APP_ENV", "testing")

        first = config_module._get_settings()
        assert first.app_name == "First App"

        # Reset and change name
        config_module._settings = None
        monkeypatch.setenv("APP_NAME", "Second App")

        second = config_module._get_settings()
        assert second.app_name == "Second App"
        assert first is not second
