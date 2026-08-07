"""
backend/testing/test_ai/test_ai_service.py

Tests for the AI analysis service.
Uses MockAIProvider — no real network calls.
"""

import json
import pytest

from backend.decision_engine.prompts import ResponseContext
from backend.decision_engine.providers.base import ProviderConfig
from backend.decision_engine.providers.mock import MockAIProvider
from backend.services.ai_service import AIAnalysisResult, AIService


def make_mock_provider(should_fail: bool = False, custom_response: str = None):
    extra = {}
    if should_fail:
        extra["should_fail"] = True
    if custom_response:
        extra["response"] = custom_response
    return MockAIProvider(config=ProviderConfig(model="mock-model", extra=extra))


def make_service(should_fail: bool = False, custom_response: str = None) -> AIService:
    return AIService(provider=make_mock_provider(should_fail, custom_response))


def make_responses():
    return [
        ResponseContext(
            question_text="How is your stress level?",
            answer_value="High",
            category="Mental Health",
        ),
        ResponseContext(
            question_text="How many hours do you sleep?",
            answer_value="6",
            category="Sleep",
        ),
    ]


class TestAIServiceSuccess:
    def test_returns_analysis_result(self):
        result = make_service().analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
        )
        assert isinstance(result, AIAnalysisResult)

    def test_success_flag_true(self):
        result = make_service().analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
        )
        assert result.success is True

    def test_explanation_populated(self):
        result = make_service().analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
        )
        assert len(result.explanation) > 0

    def test_recommendations_populated(self):
        result = make_service().analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
        )
        assert len(result.recommendations) > 0

    def test_confidence_in_range(self):
        result = make_service().analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
        )
        assert 0.0 <= result.confidence <= 1.0

    def test_provider_name_set(self):
        result = make_service().analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
        )
        assert result.provider == "mock"

    def test_optional_patient_fields_accepted(self):
        result = make_service().analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
            patient_age=55, patient_gender="male",
            medical_history="Diabetes", max_possible_score=30.0,
        )
        assert result.success is True


class TestAIServiceFailure:
    def test_returns_result_on_provider_failure(self):
        result = make_service(should_fail=True).analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
        )
        assert isinstance(result, AIAnalysisResult)

    def test_success_false_on_provider_failure(self):
        result = make_service(should_fail=True).analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
        )
        assert result.success is False

    def test_error_message_set_on_failure(self):
        result = make_service(should_fail=True).analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
        )
        assert result.error is not None and len(result.error) > 0

    def test_malformed_response_returns_failure(self):
        result = make_service(
            custom_response='{"not_valid": "response"}'
        ).analyse_screening(
            screening_id="ses_001", patient_id="pat_001",
            responses=make_responses(),
            deterministic_score=15.0, deterministic_risk_level="medium",
        )
        assert result.success is False


class TestAIServiceAvailability:
    def test_is_available_true_with_mock(self):
        assert make_service().is_available() is True

    def test_is_available_false_when_failing(self):
        assert make_service(should_fail=True).is_available() is False
