"""
backend/testing/test_decision_engine/test_parser.py

Tests for the AI response parser.
"""

import json
import pytest

from backend.decision_engine.parser import (
    AIResponseParseError,
    AIResponseParser,
    ParsedAIAssessment,
    parse_ai_response,
)


def make_valid_response(**overrides) -> str:
    data = {
        "explanation": "This is a test explanation.",
        "observations": ["Obs 1", "Obs 2"],
        "recommendations": ["Do X", "Do Y", "Do Z"],
        "confidence": 0.85,
        "reasoning": "Clinical reasoning here.",
    }
    data.update(overrides)
    return json.dumps(data)


@pytest.fixture
def parser() -> AIResponseParser:
    return AIResponseParser()


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------


class TestParserHappyPath:
    def test_parses_valid_json(self, parser):
        assert isinstance(parser.parse(make_valid_response()), ParsedAIAssessment)

    def test_explanation_extracted(self, parser):
        result = parser.parse(make_valid_response(explanation="Patient risk is moderate."))
        assert result.explanation == "Patient risk is moderate."

    def test_observations_extracted(self, parser):
        result = parser.parse(make_valid_response(observations=["A", "B"]))
        assert result.observations == ["A", "B"]

    def test_recommendations_extracted(self, parser):
        result = parser.parse(make_valid_response(recommendations=["Rec 1", "Rec 2"]))
        assert result.recommendations == ["Rec 1", "Rec 2"]

    def test_confidence_extracted(self, parser):
        result = parser.parse(make_valid_response(confidence=0.75))
        assert result.confidence == pytest.approx(0.75)

    def test_reasoning_extracted(self, parser):
        result = parser.parse(make_valid_response(reasoning="The reasoning."))
        assert result.reasoning == "The reasoning."

    def test_raw_response_preserved(self, parser):
        raw = make_valid_response()
        assert parser.parse(raw).raw_response == raw

    def test_no_warnings_on_clean_response(self, parser):
        assert parser.parse(make_valid_response()).parse_warnings == []

    def test_module_level_function(self):
        assert isinstance(parse_ai_response(make_valid_response()), ParsedAIAssessment)


# ---------------------------------------------------------------------------
# JSON extraction edge cases
# ---------------------------------------------------------------------------


class TestJSONExtraction:
    def test_handles_markdown_json_fence(self, parser):
        raw = f"```json\n{make_valid_response()}\n```"
        assert parser.parse(raw).explanation == "This is a test explanation."

    def test_handles_plain_fence(self, parser):
        raw = f"```\n{make_valid_response()}\n```"
        assert parser.parse(raw).explanation == "This is a test explanation."

    def test_handles_prose_before_json(self, parser):
        raw = f"Here is my analysis:\n{make_valid_response()}\nEnd."
        assert parser.parse(raw).recommendations != []

    def test_handles_whitespace(self, parser):
        raw = f"   \n  {make_valid_response()}  \n  "
        assert parser.parse(raw).confidence == pytest.approx(0.85)


# ---------------------------------------------------------------------------
# Error cases
# ---------------------------------------------------------------------------


class TestParserErrors:
    def test_raises_on_invalid_json(self, parser):
        with pytest.raises(AIResponseParseError, match="not valid JSON"):
            parser.parse("this is not json at all")

    def test_raises_on_missing_explanation(self, parser):
        data = {"recommendations": ["Do X"], "confidence": 0.5, "reasoning": "r"}
        with pytest.raises(AIResponseParseError, match="missing required keys"):
            parser.parse(json.dumps(data))

    def test_raises_on_missing_recommendations(self, parser):
        data = {"explanation": "e", "confidence": 0.5, "reasoning": "r"}
        with pytest.raises(AIResponseParseError, match="missing required keys"):
            parser.parse(json.dumps(data))

    def test_raises_on_empty_recommendations_list(self, parser):
        with pytest.raises(AIResponseParseError, match="no usable recommendations"):
            parser.parse(make_valid_response(recommendations=[]))

    def test_raises_on_json_array(self, parser):
        with pytest.raises(AIResponseParseError, match="Expected a JSON object"):
            parser.parse(json.dumps([1, 2, 3]))


# ---------------------------------------------------------------------------
# Degraded responses
# ---------------------------------------------------------------------------


class TestParserDegradedResponses:
    def test_missing_confidence_uses_default(self, parser):
        data = {"explanation": "e", "recommendations": ["Do X"],
                "observations": [], "reasoning": "r"}
        result = parser.parse(json.dumps(data))
        assert result.confidence == 0.5
        assert any("confidence" in w for w in result.parse_warnings)

    def test_confidence_clamped_above_one(self, parser):
        result = parser.parse(make_valid_response(confidence=1.5))
        assert result.confidence == 1.0
        assert result.parse_warnings != []

    def test_confidence_clamped_below_zero(self, parser):
        result = parser.parse(make_valid_response(confidence=-0.1))
        assert result.confidence == 0.0

    def test_missing_observations_returns_empty_list(self, parser):
        data = {"explanation": "e", "recommendations": ["Do X"],
                "confidence": 0.5, "reasoning": "r"}
        assert parser.parse(json.dumps(data)).observations == []

    def test_missing_reasoning_uses_default(self, parser):
        data = {"explanation": "e", "recommendations": ["Do X"], "confidence": 0.5}
        assert "No reasoning" in parser.parse(json.dumps(data)).reasoning
