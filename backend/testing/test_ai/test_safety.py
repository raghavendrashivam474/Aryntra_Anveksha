"""
backend/testing/test_ai/test_safety.py

Tests for the AI safety validator (M7).

Verifies that diagnostic authority claims and prescriptive
content are detected and replaced with safe fallback text.
"""

from __future__ import annotations

import pytest

from backend.decision_engine.safety import (
    AIOutputSafetyValidator,
    SafetyValidationResult,
    validate_ai_insights,
    validate_ai_text,
)


class TestSafetyValidationResult:
    def test_clean_text_not_flagged(self):
        validator = AIOutputSafetyValidator()
        result = validator.validate_text(
            "Your responses suggest elevated lifestyle risk factors."
        )
        assert result.flagged is False
        assert result.safe_text == result.original

    def test_flagged_result_has_safe_replacement(self):
        validator = AIOutputSafetyValidator()
        result = validator.validate_text("You definitely have diabetes.")
        assert result.flagged is True
        assert len(result.safe_text) > 0
        assert result.safe_text != result.original

    def test_empty_string_not_flagged(self):
        validator = AIOutputSafetyValidator()
        result = validator.validate_text("")
        assert result.flagged is False

    def test_none_like_empty_not_flagged(self):
        validator = AIOutputSafetyValidator()
        result = validator.validate_text("   ")
        assert result.flagged is False


class TestDiagnosticPatterns:
    """Diagnostic authority claims must be flagged."""

    @pytest.mark.parametrize("text", [
        "You definitely have diabetes.",
        "You certainly have hypertension.",
        "You have cancer.",
        "You are diagnosed with a serious condition.",
        "The diagnosis is confirmed.",
        "Confirmed diagnosis of heart disease.",
        "You suffer from chronic fatigue.",
    ])
    def test_diagnostic_claim_is_flagged(self, text):
        validator = AIOutputSafetyValidator()
        result = validator.validate_text(text)
        assert result.flagged is True, f"Expected flagged for: {text!r}"

    def test_flagged_reasons_populated(self):
        validator = AIOutputSafetyValidator()
        result = validator.validate_text("You definitely have diabetes.")
        assert len(result.reasons) > 0


class TestPrescriptivePatterns:
    """Prescriptive medication or treatment instructions must be flagged."""

    @pytest.mark.parametrize("text", [
        "Take medication twice daily.",
        "Stop taking your medication immediately.",
        "I would prescribe metformin.",
        "Take 500mg of ibuprofen.",
        "A dosage of 10ml is recommended.",
    ])
    def test_prescriptive_content_is_flagged(self, text):
        validator = AIOutputSafetyValidator()
        result = validator.validate_text(text)
        assert result.flagged is True, f"Expected flagged for: {text!r}"


class TestSafeText:
    """Safe, appropriate clinical language must not be flagged."""

    @pytest.mark.parametrize("text", [
        "Your responses indicate elevated risk factors associated with lifestyle choices.",
        "Consider discussing these findings with a qualified healthcare professional.",
        "Your screening result suggests some areas worth reviewing with your doctor.",
        "Risk factors were identified in your responses that may warrant attention.",
        "Protective factors were also noted in your responses.",
        "A follow-up conversation with your GP may be beneficial.",
    ])
    def test_safe_text_not_flagged(self, text):
        validator = AIOutputSafetyValidator()
        result = validator.validate_text(text)
        assert result.flagged is False, f"Expected clean for: {text!r}"


class TestValidateList:
    def test_clean_list_unchanged(self):
        validator = AIOutputSafetyValidator()
        items = [
            "Consider speaking to a healthcare professional.",
            "Review your sleep habits.",
        ]
        result = validator.validate_list(items)
        assert result == items

    def test_unsafe_item_replaced(self):
        validator = AIOutputSafetyValidator()
        items = [
            "Consider speaking to a healthcare professional.",
            "You definitely have diabetes.",
        ]
        result = validator.validate_list(items)
        assert result[0] == items[0]
        assert result[1] != items[1]

    def test_empty_list_returns_empty(self):
        validator = AIOutputSafetyValidator()
        assert validator.validate_list([]) == []


class TestValidateInsightsDict:
    def test_clean_dict_unchanged(self):
        validator = AIOutputSafetyValidator()
        data = {
            "summary": "Your screening suggests some lifestyle risk factors.",
            "key_findings": ["Elevated stress reported."],
            "risk_factors": ["Low physical activity."],
            "protective_factors": ["Regular meal patterns noted."],
            "lifestyle_insights": ["Sleep duration appears low."],
            "follow_up_suggestions": ["Discuss with your GP."],
        }
        result = validator.validate_insights_dict(data)
        assert result["summary"] == data["summary"]
        assert result["key_findings"] == data["key_findings"]

    def test_unsafe_summary_replaced(self):
        validator = AIOutputSafetyValidator()
        data = {
            "summary": "You definitely have diabetes.",
            "key_findings": [],
            "risk_factors": [],
            "protective_factors": [],
            "lifestyle_insights": [],
            "follow_up_suggestions": [],
        }
        result = validator.validate_insights_dict(data)
        assert result["summary"] != data["summary"]

    def test_unsafe_list_item_replaced(self):
        validator = AIOutputSafetyValidator()
        data = {
            "summary": "Safe summary.",
            "key_findings": ["You have cancer."],
            "risk_factors": [],
            "protective_factors": [],
            "lifestyle_insights": [],
            "follow_up_suggestions": [],
        }
        result = validator.validate_insights_dict(data)
        assert result["key_findings"][0] != "You have cancer."

    def test_original_dict_not_mutated(self):
        validator = AIOutputSafetyValidator()
        data = {
            "summary": "You definitely have diabetes.",
            "key_findings": [],
            "risk_factors": [],
            "protective_factors": [],
            "lifestyle_insights": [],
            "follow_up_suggestions": [],
        }
        original_summary = data["summary"]
        validator.validate_insights_dict(data)
        assert data["summary"] == original_summary


class TestModuleLevelFunctions:
    def test_validate_ai_text_clean(self):
        result = validate_ai_text(
            "Consider discussing with a healthcare professional."
        )
        assert isinstance(result, SafetyValidationResult)
        assert result.flagged is False

    def test_validate_ai_text_unsafe(self):
        result = validate_ai_text("You definitely have diabetes.")
        assert result.flagged is True

    def test_validate_ai_insights_returns_dict(self):
        data = {
            "summary": "Safe summary.",
            "key_findings": [],
            "risk_factors": [],
            "protective_factors": [],
            "lifestyle_insights": [],
            "follow_up_suggestions": [],
        }
        result = validate_ai_insights(data)
        assert isinstance(result, dict)
