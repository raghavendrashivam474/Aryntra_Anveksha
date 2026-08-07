"""
backend/decision_engine/providers/mock.py

Mock AI provider for automated testing.

Returns deterministic, configurable responses.
Never makes network calls.
"""

from __future__ import annotations

import json
import logging

from backend.decision_engine.providers.base import (
    AIProviderError,
    BaseAIProvider,
    ProviderConfig,
    ProviderResponse,
)

logger = logging.getLogger(__name__)

_DEFAULT_RESPONSE = json.dumps(
    {
        "explanation": (
            "Based on the submitted responses, the screening indicates "
            "a level of risk that warrants clinical attention."
        ),
        "observations": [
            "Patient reported elevated stress levels.",
            "Sleep disturbance noted across multiple responses.",
            "Physical activity is below recommended levels.",
        ],
        "recommendations": [
            "Schedule a follow-up appointment within two weeks.",
            "Consider a structured sleep hygiene programme.",
            "Introduce daily moderate-intensity exercise.",
        ],
        "confidence": 0.82,
        "reasoning": (
            "The pattern of responses is consistent with early-stage "
            "lifestyle-related risk factors. Deterministic score aligns "
            "with AI analysis."
        ),
    }
)


class MockAIProvider(BaseAIProvider):
    """
    Deterministic provider used in automated tests.

    Behaviour controlled via ProviderConfig.extra:
        response      — JSON string to return (default: _DEFAULT_RESPONSE)
        should_fail   — If True, raises AIProviderError
        fail_message  — Error message when should_fail is True
    """

    def __init__(self, config: ProviderConfig) -> None:
        super().__init__(config)
        self._response_text: str = config.extra.get(
            "response", _DEFAULT_RESPONSE
        )
        self._should_fail: bool = config.extra.get("should_fail", False)
        self._fail_message: str = config.extra.get(
            "fail_message", "Mock provider forced failure"
        )

    @property
    def provider_name(self) -> str:
        return "mock"

    def _execute_prompt(self, prompt: str) -> ProviderResponse:
        if self._should_fail:
            raise AIProviderError(self._fail_message)

        return ProviderResponse(
            raw_text=self._response_text,
            model=self.config.model,
            provider=self.provider_name,
            prompt_tokens=len(prompt.split()),
            completion_tokens=len(self._response_text.split()),
        )

    def health_check(self) -> bool:
        return not self._should_fail
