"""
backend/testing/test_decision_engine/test_prompts.py

Tests for the prompt builder.
"""

import pytest

from backend.decision_engine.prompts import (
    PatientContext,
    ResponseContext,
    ScreeningContext,
    build_screening_prompt,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def patient():
    return PatientContext(
        patient_id="pat_001",
        age=45,
        gender="female",
        medical_history="Hypertension, managed with medication",
    )


@pytest.fixture
def responses():
    return [
        ResponseContext(
            question_text="How would you rate your stress level?",
            answer_value="High",
            category="Mental Health",
        ),
        ResponseContext(
            question_text="How many hours do you sleep per night?",
            answer_value="5",
            category="Sleep",
        ),
        ResponseContext(
            question_text="How often do you exercise?",
            answer_value="Rarely",
            category="Physical Activity",
        ),
    ]


@pytest.fixture
def context(patient, responses):
    return ScreeningContext(
        screening_id="ses_042",
        patient=patient,
        responses=responses,
        deterministic_score=18.0,
        deterministic_risk_level="low",
        max_possible_score=30.0,
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestBuildScreeningPrompt:
    def test_returns_string(self, context):
        prompt = build_screening_prompt(context)
        assert isinstance(prompt, str)

    def test_contains_patient_id(self, context):
        prompt = build_screening_prompt(context)
        assert "pat_001" in prompt

    def test_contains_age(self, context):
        prompt = build_screening_prompt(context)
        assert "45" in prompt

    def test_contains_gender(self, context):
        prompt = build_screening_prompt(context)
        assert "female" in prompt

    def test_contains_medical_history(self, context):
        prompt = build_screening_prompt(context)
        assert "Hypertension" in prompt

    def test_contains_risk_level_uppercased(self, context):
        prompt = build_screening_prompt(context)
        assert "LOW" in prompt

    def test_contains_score(self, context):
        prompt = build_screening_prompt(context)
        assert "18.0" in prompt

    def test_contains_percentage(self, context):
        prompt = build_screening_prompt(context)
        assert "60.0%" in prompt

    def test_contains_all_questions(self, context, responses):
        prompt = build_screening_prompt(context)
        for r in responses:
            assert r.question_text in prompt

    def test_contains_all_answers(self, context, responses):
        prompt = build_screening_prompt(context)
        for r in responses:
            assert r.answer_value in prompt

    def test_contains_categories(self, context):
        prompt = build_screening_prompt(context)
        assert "Mental Health" in prompt
        assert "Sleep" in prompt

    def test_contains_json_schema_keys(self, context):
        prompt = build_screening_prompt(context)
        assert "explanation" in prompt
        assert "recommendations" in prompt
        assert "confidence" in prompt

    def test_no_max_score_omits_percentage(self, patient, responses):
        ctx = ScreeningContext(
            screening_id="ses_001",
            patient=patient,
            responses=responses,
            deterministic_score=10.0,
            deterministic_risk_level="low",
            max_possible_score=None,
        )
        prompt = build_screening_prompt(ctx)
        assert "%" not in prompt

    def test_empty_responses_handled(self, patient):
        ctx = ScreeningContext(
            screening_id="ses_001",
            patient=patient,
            responses=[],
            deterministic_score=0.0,
            deterministic_risk_level="low",
        )
        prompt = build_screening_prompt(ctx)
        assert "No responses recorded" in prompt

    def test_minimal_patient_no_none_in_output(self):
        ctx = ScreeningContext(
            screening_id="ses_001",
            patient=PatientContext(patient_id="pat_099"),
            responses=[],
            deterministic_score=5.0,
            deterministic_risk_level="low",
        )
        prompt = build_screening_prompt(ctx)
        assert "pat_099" in prompt
        assert "None" not in prompt
