"""
backend/decision_engine/providers/mock.py

Mock AI provider for automated testing.

Returns deterministic, configurable responses.
Never makes network calls.

M7 update:
    Default response now includes all structured insight fields
    (summary, key_findings, risk_factors, protective_factors,
    lifestyle_insights, follow_up_suggestions) alongside the
    existing legacy fields. All existing tests remain unaffected.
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
        # Legacy fields — required by existing parser and tests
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

        # M7 structured insight fields
        "summary": (
            "Your screening responses suggest some lifestyle-related risk "
            "factors that may benefit from professional review."
        ),
        "key_findings": [
            "Elevated stress levels reported across multiple responses.",
            "Sleep duration appears below recommended guidelines.",
            "Physical activity levels are lower than advisable.",
        ],
        "risk_factors": [
            "Chronic stress may contribute to cardiovascular and metabolic risk.",
            "Insufficient sleep is associated with a range of health impacts.",
        ],
        "protective_factors": [
            "Patient engaged with the screening process, indicating health awareness.",
        ],
        "lifestyle_insights": [
            "Stress and sleep patterns appear interconnected in the responses.",
            "Low physical activity may be compounding other risk indicators.",
        ],
        "follow_up_suggestions": [
            "Consider discussing stress management strategies with a healthcare professional.",
            "A review of sleep habits with a qualified practitioner may be beneficial.",
            "Explore options for increasing daily physical activity appropriate to your circumstances.",
        ],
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
