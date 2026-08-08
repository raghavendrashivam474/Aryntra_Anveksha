"""
backend/testing/test_ai/test_explainability.py

Tests for explainability — verifying the separation between
deterministic assessment and AI interpretation (M7).

The deterministic assessment must always be present and unchanged.
The AI interpretation must be clearly separate and labelled.
"""

from __future__ import annotations

import pytest

from backend.decision_engine.prompts import ResponseContext
from backend.decision_engine.providers.base import ProviderConfig
from backend.decision_engine.providers.mock import MockAIProvider
from backend.domain.ai_assessment import CombinedScreeningResult
from backend.domain.ai_insights import AIHealthInsights
from backend.services.ai_service import AIService
from backend.services.screening_service_ai_mixin import build_combined_result


def make_service(should_fail: bool = False) -> AIService:
    config = ProviderConfig(
        model="mock-model",
        extra={"should_fail": should_fail},
    )
    return AIService(provider=MockAIProvider(config=config))


def sample_responses():
    return [
        ResponseContext(
            question_text="How is your stress level?",
            answer_value="High",
            category="Mental Health",
        )
    ]


STATIC_RECS = ["See your doctor.", "Exercise regularly."]


class TestDeterministicPreservation:
    """Deterministic values must be unchanged regardless of AI outcome."""

    def test_deterministic_score_preserved_when_ai_succeeds(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=45.0,
            deterministic_risk_level="medium",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        assert result.deterministic_score == 45.0

    def test_deterministic_score_preserved_when_ai_fails(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=45.0,
            deterministic_risk_level="medium",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=True),
        )
        assert result.deterministic_score == 45.0

    def test_deterministic_risk_preserved_when_ai_succeeds(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=75.0,
            deterministic_risk_level="high",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        assert result.deterministic_risk_level == "high"

    def test_deterministic_risk_preserved_when_ai_fails(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=75.0,
            deterministic_risk_level="high",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=True),
        )
        assert result.deterministic_risk_level == "high"


class TestAISeparation:
    """AI fields must be clearly separate from deterministic fields."""

    def test_combined_result_has_ai_assessment(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        assert result.ai_assessment is not None

    def test_combined_result_has_insights(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        assert isinstance(result.insights, AIHealthInsights)

    def test_ai_enhanced_true_when_available(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        assert result.ai_enhanced is True

    def test_ai_enhanced_false_when_unavailable(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=True),
        )
        assert result.ai_enhanced is False

    def test_insights_populated_when_ai_succeeds(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        assert result.insights.is_populated() is True

    def test_insights_unavailable_when_ai_fails(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=True),
        )
        assert result.insights.is_populated() is False


class TestRecommendationSources:
    """Recommendations must be traceable to their source."""

    def test_recommendations_have_source_field(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        for rec in result.recommendations:
            assert rec.source in ("ai", "deterministic")

    def test_all_deterministic_on_ai_failure(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=True),
        )
        assert all(r.source == "deterministic" for r in result.recommendations)

    def test_ai_recommendations_present_on_success(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        sources = [r.source for r in result.recommendations]
        assert "ai" in sources


class TestMetadata:
    """AI metadata must be present and traceable (M7)."""

    def test_ai_assessment_has_prompt_version(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        assert result.ai_assessment.prompt_version != "unknown"
        assert len(result.ai_assessment.prompt_version) > 0

    def test_ai_assessment_has_generated_at(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        assert result.ai_assessment.generated_at is not None

    def test_ai_assessment_has_provider(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=20.0,
            deterministic_risk_level="low",
            deterministic_recommendations=STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=make_service(should_fail=False),
        )
        assert result.ai_assessment.ai_provider == "mock"
