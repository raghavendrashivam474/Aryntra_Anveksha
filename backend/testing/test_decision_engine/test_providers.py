"""
backend/testing/test_decision_engine/test_providers.py

Tests for the AI provider layer.
Uses MockAIProvider — no real LLM calls.
"""

import json
import pytest

from backend.decision_engine.providers.base import (
    AIProviderError,
    BaseAIProvider,
    ProviderConfig,
    ProviderResponse,
)
from backend.decision_engine.providers.mock import MockAIProvider


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def default_config() -> ProviderConfig:
    return ProviderConfig(model="test-model", temperature=0.3, max_tokens=512)


@pytest.fixture
def mock_provider(default_config) -> MockAIProvider:
    return MockAIProvider(config=default_config)


@pytest.fixture
def failing_provider() -> MockAIProvider:
    config = ProviderConfig(
        model="test-model",
        extra={"should_fail": True, "fail_message": "Intentional test failure"},
    )
    return MockAIProvider(config=config)


# ---------------------------------------------------------------------------
# ProviderConfig & ProviderResponse
# ---------------------------------------------------------------------------


class TestProviderConfig:
    def test_defaults(self, default_config):
        assert default_config.model == "test-model"
        assert default_config.temperature == 0.3
        assert default_config.max_tokens == 512
        assert default_config.extra == {}

    def test_total_tokens_none_when_not_set(self):
        response = ProviderResponse(raw_text="test", model="m", provider="mock")
        assert response.total_tokens is None

    def test_total_tokens_calculated(self):
        response = ProviderResponse(
            raw_text="test",
            model="m",
            provider="mock",
            prompt_tokens=10,
            completion_tokens=20,
        )
        assert response.total_tokens == 30


# ---------------------------------------------------------------------------
# MockAIProvider
# ---------------------------------------------------------------------------


class TestMockAIProvider:
    def test_provider_name(self, mock_provider):
        assert mock_provider.provider_name == "mock"

    def test_complete_returns_response(self, mock_provider):
        response = mock_provider.complete("hello")
        assert isinstance(response, ProviderResponse)
        assert response.success is True
        assert response.provider == "mock"

    def test_response_is_valid_json(self, mock_provider):
        response = mock_provider.complete("test prompt")
        data = json.loads(response.raw_text)
        assert "recommendations" in data
        assert "explanation" in data

    def test_token_counts_populated(self, mock_provider):
        response = mock_provider.complete("hello world")
        assert response.prompt_tokens is not None
        assert response.completion_tokens is not None

    def test_health_check_true(self, mock_provider):
        assert mock_provider.health_check() is True

    def test_failing_provider_raises(self, failing_provider):
        with pytest.raises(AIProviderError, match="Intentional test failure"):
            failing_provider.complete("hello")

    def test_failing_provider_health_check_false(self, failing_provider):
        assert failing_provider.health_check() is False

    def test_custom_response(self):
        custom = json.dumps(
            {
                "explanation": "Custom explanation",
                "recommendations": ["Do X"],
                "observations": [],
                "confidence": 0.9,
                "reasoning": "Custom reasoning",
            }
        )
        config = ProviderConfig(model="test-model", extra={"response": custom})
        provider = MockAIProvider(config=config)
        response = provider.complete("test")
        data = json.loads(response.raw_text)
        assert data["explanation"] == "Custom explanation"

    def test_repr(self, mock_provider):
        r = repr(mock_provider)
        assert "MockAIProvider" in r
        assert "test-model" in r


# ---------------------------------------------------------------------------
# Abstract enforcement
# ---------------------------------------------------------------------------


class TestBaseAbstract:
    def test_cannot_instantiate_base(self, default_config):
        with pytest.raises(TypeError):
            BaseAIProvider(default_config)  # type: ignore
