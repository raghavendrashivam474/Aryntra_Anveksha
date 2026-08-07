"""
conftest.py
-----------
Pytest configuration for the config test suite.

Responsibilities:
    - Reset the config singleton between tests
    - Provide shared fixtures

Why singleton reset matters:
    The config package caches a settings instance in _settings.
    Without resetting it, the first test to trigger load_settings()
    would poison the cache for all subsequent tests.
"""

from __future__ import annotations

import os
import pytest
import backend.core.config as config_module


VALID_SECRET = "a-sufficiently-long-secret-key-for-testing-purposes"


@pytest.fixture(autouse=True)
def reset_config_singleton():
    """
    Reset the cached settings singleton before every test.

    autouse=True means this fixture runs automatically for every test
    in this directory — no test needs to request it explicitly.

    This guarantees each test starts with a clean slate and
    environment variable changes via monkeypatch take full effect.
    """
    config_module._settings = None
    yield
    config_module._settings = None


@pytest.fixture(autouse=True)
def base_environment(monkeypatch):
    """
    Set the minimum valid environment for every test.

    Tests that need different values override with their own monkeypatch calls.
    Tests that need SECRET_KEY absent must explicitly delete it.
    """
    monkeypatch.setenv("SECRET_KEY", VALID_SECRET)
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.delenv("APP_DEBUG", raising=False)
    monkeypatch.delenv("APP_NAME", raising=False)
    monkeypatch.delenv("APP_VERSION", raising=False)
