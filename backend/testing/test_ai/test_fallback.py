"""
backend/testing/test_ai/test_fallback.py

Tests that the system degrades gracefully when AI is unavailable.

Core requirement: AI failure must never fail a screening.
"""

import pytest

from backend.decision_engine.prompts import ResponseContext
from backend.decision_engine.providers.base import ProviderConfig
from backend.decision_engine.providers.mock import MockAIProvider
from backend.domain.ai_assessment import AIAssessmentResult, CombinedScreeningResult
from backend.services.ai_service import AIService
from backend.services.screening_service_ai_mixin import build_combined_result


def failing_service() -> AIService:
    config = ProviderConfig(model="mock", extra={"should_fail": True})
    return AIService(provider=MockAIProvider(config=config))


def working_service() -> AIService:
    config = ProviderConfig(model="mock")
    return AIService(provider=MockAIProvider(config=config))


def sample_responses():
    return [ResponseContext(question_text="Stress level?", answer_value="High")]


_STATIC_RECS = ["See your doctor.", "Exercise.", "Eat well."]


class TestAIServiceFallback:
    def test_analyse_never_raises(self):
        result = failing_service().analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=sample_responses(),
            deterministic_score=10.0, deterministic_risk_level="low",
        )
        assert result is not None

    def test_analyse_returns_failure_result(self):
        result = failing_service().analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=sample_responses(),
            deterministic_score=10.0, deterministic_risk_level="low",
        )
        assert result.success is False

    def test_is_available_false_when_failing(self):
        assert failing_service().is_available() is False


class TestBuildCombinedResultFallback:
    def test_returns_combined_result_when_ai_fails(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=12.0, deterministic_risk_level="medium",
            deterministic_recommendations=_STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=failing_service(),
        )
        assert isinstance(result, CombinedScreeningResult)

    def test_ai_assessment_unavailable_on_failure(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=12.0, deterministic_risk_level="medium",
            deterministic_recommendations=_STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=failing_service(),
        )
        assert result.ai_assessment.available is False

    def test_recommendations_still_present_on_failure(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=12.0, deterministic_risk_level="medium",
            deterministic_recommendations=_STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=failing_service(),
        )
        assert len(result.recommendations) > 0

    def test_deterministic_recommendations_used_as_fallback(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=12.0, deterministic_risk_level="medium",
            deterministic_recommendations=_STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=failing_service(),
        )
        assert all(r.source == "deterministic" for r in result.recommendations)

    def test_deterministic_score_preserved(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=12.0, deterministic_risk_level="medium",
            deterministic_recommendations=_STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=failing_service(),
        )
        assert result.deterministic_score == 12.0

    def test_deterministic_risk_preserved(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=12.0, deterministic_risk_level="medium",
            deterministic_recommendations=_STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=failing_service(),
        )
        assert result.deterministic_risk_level == "medium"


class TestBuildCombinedResultSuccess:
    def test_ai_enhanced_true_when_ai_works(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=12.0, deterministic_risk_level="medium",
            deterministic_recommendations=_STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=working_service(),
        )
        assert result.ai_enhanced is True

    def test_ai_assessment_available_when_ai_works(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=12.0, deterministic_risk_level="medium",
            deterministic_recommendations=_STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=working_service(),
        )
        assert result.ai_assessment.available is True

    def test_recommendations_include_ai_source(self):
        result = build_combined_result(
            screening_id="ses_001", patient_id="pat_001",
            deterministic_score=12.0, deterministic_risk_level="medium",
            deterministic_recommendations=_STATIC_RECS,
            response_contexts=sample_responses(),
            ai_service=working_service(),
        )
        assert "ai" in [r.source for r in result.recommendations]
