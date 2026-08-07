"""
backend/testing/test_ai/test_ai_domain.py

Tests for AI-specific domain objects.
"""

import pytest

from backend.domain.ai_assessment import (
    AIAssessmentResult,
    CombinedScreeningResult,
    EnhancedRecommendation,
)


class TestAIAssessmentResult:
    def test_creates_successfully(self):
        result = AIAssessmentResult(
            ai_summary="Summary", ai_confidence=0.8, ai_reasoning="Reasoning"
        )
        assert result.available is True

    def test_unavailable_factory(self):
        result = AIAssessmentResult.unavailable()
        assert result.available is False
        assert result.ai_confidence == 0.0
        assert result.ai_provider == "none"

    def test_observations_default_empty(self):
        result = AIAssessmentResult(
            ai_summary="s", ai_confidence=0.5, ai_reasoning="r"
        )
        assert result.ai_observations == []


class TestEnhancedRecommendation:
    def test_to_dict(self):
        rec = EnhancedRecommendation(text="Do X", source="ai", priority=0)
        d = rec.to_dict()
        assert d["text"] == "Do X"
        assert d["source"] == "ai"
        assert d["priority"] == 0


class TestCombinedScreeningResult:
    def test_ai_enhanced_true_when_available(self):
        ai = AIAssessmentResult(
            ai_summary="s", ai_confidence=0.8, ai_reasoning="r", available=True
        )
        result = CombinedScreeningResult(
            deterministic_score=10.0,
            deterministic_risk_level="low",
            ai_assessment=ai,
        )
        assert result.ai_enhanced is True

    def test_ai_enhanced_false_when_unavailable(self):
        result = CombinedScreeningResult(
            deterministic_score=10.0,
            deterministic_risk_level="low",
            ai_assessment=AIAssessmentResult.unavailable(),
        )
        assert result.ai_enhanced is False
