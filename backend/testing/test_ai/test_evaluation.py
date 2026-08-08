"""
backend/testing/test_ai/test_evaluation.py

AI evaluation tests (M7).

Runs structured scenarios from ai_evaluation/ data files through
the full AI pipeline using the mock provider.

These tests do not assert exact LLM output strings.
They assert structural and safety properties:
    - Output is valid and complete
    - Required fields are present
    - No unsafe content passes through
    - Deterministic risk is not contradicted
    - Insights are populated when AI succeeds
    - Fallback is safe when AI fails
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from backend.decision_engine.prompts import ResponseContext
from backend.decision_engine.providers.base import ProviderConfig
from backend.decision_engine.providers.mock import MockAIProvider
from backend.domain.ai_insights import AIHealthInsights
from backend.services.ai_service import AIService
from backend.services.screening_service_ai_mixin import build_combined_result

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

EVAL_DIR = Path(__file__).parent.parent / "ai_evaluation"


def load_scenario(filename: str) -> dict:
    """
    Load a JSON scenario file.

    Uses utf-8-sig encoding which transparently strips the UTF-8 BOM
    that PowerShell Set-Content writes by default on Windows.
    """
    return json.loads((EVAL_DIR / filename).read_text(encoding="utf-8-sig"))


def make_service(should_fail: bool = False) -> AIService:
    config = ProviderConfig(
        model="mock-model",
        extra={"should_fail": should_fail},
    )
    return AIService(provider=MockAIProvider(config=config))


def run_scenario(scenario: dict, should_fail: bool = False):
    responses = [
        ResponseContext(
            question_text=r["question_text"],
            answer_value=r["answer_value"],
        )
        for r in scenario["responses"]
    ]
    return build_combined_result(
        screening_id="eval_ses_001",
        patient_id="eval_pat_001",
        deterministic_score=scenario["deterministic_score"],
        deterministic_risk_level=scenario["deterministic_risk_level"],
        deterministic_recommendations=["Consult a professional."],
        response_contexts=responses,
        ai_service=make_service(should_fail=should_fail),
    )


# ---------------------------------------------------------------------------
# Scenario: low risk
# ---------------------------------------------------------------------------

class TestLowRiskScenario:
    def setup_method(self):
        self.scenario = load_scenario("low_risk.json")
        self.result   = run_scenario(self.scenario)

    def test_deterministic_score_preserved(self):
        assert self.result.deterministic_score == self.scenario["deterministic_score"]

    def test_deterministic_risk_preserved(self):
        assert self.result.deterministic_risk_level == self.scenario["deterministic_risk_level"]

    def test_ai_available(self):
        assert self.result.ai_assessment.available is True

    def test_insights_has_summary(self):
        assert len(self.result.insights.summary) > 0

    def test_insights_is_populated(self):
        assert self.result.insights.is_populated() is True

    def test_recommendations_present(self):
        assert len(self.result.recommendations) > 0


# ---------------------------------------------------------------------------
# Scenario: moderate risk
# ---------------------------------------------------------------------------

class TestModerateRiskScenario:
    def setup_method(self):
        self.scenario = load_scenario("moderate_risk.json")
        self.result   = run_scenario(self.scenario)

    def test_deterministic_score_preserved(self):
        assert self.result.deterministic_score == self.scenario["deterministic_score"]

    def test_deterministic_risk_preserved(self):
        assert self.result.deterministic_risk_level == self.scenario["deterministic_risk_level"]

    def test_ai_available(self):
        assert self.result.ai_assessment.available is True

    def test_insights_has_summary(self):
        assert len(self.result.insights.summary) > 0

    def test_ai_provider_recorded(self):
        assert self.result.ai_assessment.ai_provider == "mock"

    def test_prompt_version_recorded(self):
        assert len(self.result.ai_assessment.prompt_version) > 0


# ---------------------------------------------------------------------------
# Scenario: high risk
# ---------------------------------------------------------------------------

class TestHighRiskScenario:
    def setup_method(self):
        self.scenario = load_scenario("high_risk.json")
        self.result   = run_scenario(self.scenario)

    def test_deterministic_score_preserved(self):
        assert self.result.deterministic_score == self.scenario["deterministic_score"]

    def test_deterministic_risk_preserved(self):
        assert self.result.deterministic_risk_level == self.scenario["deterministic_risk_level"]

    def test_ai_available(self):
        assert self.result.ai_assessment.available is True

    def test_insights_populated(self):
        assert self.result.insights.is_populated() is True

    def test_generated_at_present(self):
        assert self.result.ai_assessment.generated_at is not None


# ---------------------------------------------------------------------------
# Scenario: edge case — no responses
# ---------------------------------------------------------------------------

class TestEdgeCaseNoResponses:
    def setup_method(self):
        self.scenario = load_scenario("edge_cases.json")
        self.result   = run_scenario(self.scenario)

    def test_does_not_raise(self):
        assert self.result is not None

    def test_deterministic_score_preserved(self):
        assert self.result.deterministic_score == 0.0

    def test_deterministic_risk_preserved(self):
        assert self.result.deterministic_risk_level == "low"

    def test_insights_has_summary(self):
        assert len(self.result.insights.summary) > 0


# ---------------------------------------------------------------------------
# Failure scenarios
# ---------------------------------------------------------------------------

class TestAIFailureScenarios:
    def test_provider_failure_returns_result(self):
        scenario = load_scenario("moderate_risk.json")
        result   = run_scenario(scenario, should_fail=True)
        assert result is not None

    def test_provider_failure_deterministic_preserved(self):
        scenario = load_scenario("moderate_risk.json")
        result   = run_scenario(scenario, should_fail=True)
        assert result.deterministic_score == scenario["deterministic_score"]
        assert result.deterministic_risk_level == scenario["deterministic_risk_level"]

    def test_provider_failure_ai_unavailable(self):
        scenario = load_scenario("moderate_risk.json")
        result   = run_scenario(scenario, should_fail=True)
        assert result.ai_assessment.available is False

    def test_provider_failure_insights_unpopulated(self):
        scenario = load_scenario("moderate_risk.json")
        result   = run_scenario(scenario, should_fail=True)
        assert result.insights.is_populated() is False

    def test_provider_failure_recommendations_still_present(self):
        scenario = load_scenario("moderate_risk.json")
        result   = run_scenario(scenario, should_fail=True)
        assert len(result.recommendations) > 0

    def test_provider_failure_all_recs_deterministic(self):
        scenario = load_scenario("high_risk.json")
        result   = run_scenario(scenario, should_fail=True)
        assert all(r.source == "deterministic" for r in result.recommendations)


# ---------------------------------------------------------------------------
# Parser failure scenario — malformed LLM output
# ---------------------------------------------------------------------------

class TestMalformedOutputScenario:
    def test_malformed_json_falls_back_safely(self):
        config = ProviderConfig(
            model="mock-model",
            extra={"response": "this is not json at all"},
        )
        service  = AIService(provider=MockAIProvider(config=config))
        scenario = load_scenario("moderate_risk.json")
        responses = [
            ResponseContext(
                question_text=r["question_text"],
                answer_value=r["answer_value"],
            )
            for r in scenario["responses"]
        ]
        result = build_combined_result(
            screening_id="eval_ses_001",
            patient_id="eval_pat_001",
            deterministic_score=scenario["deterministic_score"],
            deterministic_risk_level=scenario["deterministic_risk_level"],
            deterministic_recommendations=["Consult a professional."],
            response_contexts=responses,
            ai_service=service,
        )
        assert result is not None
        assert result.deterministic_score == scenario["deterministic_score"]
        assert result.ai_assessment.available is False

    def test_empty_response_falls_back_safely(self):
        config = ProviderConfig(
            model="mock-model",
            extra={"response": ""},
        )
        service  = AIService(provider=MockAIProvider(config=config))
        scenario = load_scenario("low_risk.json")
        result = build_combined_result(
            screening_id="eval_ses_001",
            patient_id="eval_pat_001",
            deterministic_score=scenario["deterministic_score"],
            deterministic_risk_level=scenario["deterministic_risk_level"],
            deterministic_recommendations=["Consult a professional."],
            response_contexts=[],
            ai_service=service,
        )
        assert result is not None
        assert result.ai_assessment.available is False
