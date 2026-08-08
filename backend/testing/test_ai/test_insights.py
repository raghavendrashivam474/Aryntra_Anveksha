"""
backend/testing/test_ai/test_insights.py

Tests for the AIHealthInsights domain object (M7).
"""

from __future__ import annotations

import pytest

from backend.domain.ai_insights import AIHealthInsights


class TestAIHealthInsightsConstruction:
    def test_creates_with_summary_only(self):
        ins = AIHealthInsights(summary="Test summary.")
        assert ins.summary == "Test summary."

    def test_list_fields_default_empty(self):
        ins = AIHealthInsights(summary="s")
        assert ins.key_findings == []
        assert ins.risk_factors == []
        assert ins.protective_factors == []
        assert ins.lifestyle_insights == []
        assert ins.follow_up_suggestions == []

    def test_creates_with_all_fields(self):
        ins = AIHealthInsights(
            summary="Summary.",
            key_findings=["Finding A"],
            risk_factors=["Risk A"],
            protective_factors=["Protective A"],
            lifestyle_insights=["Lifestyle A"],
            follow_up_suggestions=["Follow-up A"],
        )
        assert ins.key_findings == ["Finding A"]
        assert ins.risk_factors == ["Risk A"]
        assert ins.protective_factors == ["Protective A"]
        assert ins.lifestyle_insights == ["Lifestyle A"]
        assert ins.follow_up_suggestions == ["Follow-up A"]


class TestAIHealthInsightsUnavailable:
    def test_unavailable_returns_instance(self):
        ins = AIHealthInsights.unavailable()
        assert isinstance(ins, AIHealthInsights)

    def test_unavailable_summary_is_set(self):
        ins = AIHealthInsights.unavailable()
        assert len(ins.summary) > 0

    def test_unavailable_lists_are_empty(self):
        ins = AIHealthInsights.unavailable()
        assert ins.key_findings == []
        assert ins.risk_factors == []
        assert ins.protective_factors == []
        assert ins.lifestyle_insights == []
        assert ins.follow_up_suggestions == []

    def test_unavailable_is_not_populated(self):
        ins = AIHealthInsights.unavailable()
        assert ins.is_populated() is False


class TestAIHealthInsightsIsPopulated:
    def test_not_populated_when_all_lists_empty(self):
        ins = AIHealthInsights(summary="s")
        assert ins.is_populated() is False

    def test_populated_when_key_findings_present(self):
        ins = AIHealthInsights(summary="s", key_findings=["Finding"])
        assert ins.is_populated() is True

    def test_populated_when_risk_factors_present(self):
        ins = AIHealthInsights(summary="s", risk_factors=["Risk"])
        assert ins.is_populated() is True

    def test_populated_when_protective_factors_present(self):
        ins = AIHealthInsights(summary="s", protective_factors=["Protective"])
        assert ins.is_populated() is True

    def test_populated_when_lifestyle_insights_present(self):
        ins = AIHealthInsights(summary="s", lifestyle_insights=["Lifestyle"])
        assert ins.is_populated() is True

    def test_populated_when_follow_up_suggestions_present(self):
        ins = AIHealthInsights(summary="s", follow_up_suggestions=["Follow-up"])
        assert ins.is_populated() is True


class TestAIHealthInsightsToDict:
    def test_to_dict_returns_dict(self):
        ins = AIHealthInsights(summary="s")
        assert isinstance(ins.to_dict(), dict)

    def test_to_dict_contains_all_keys(self):
        ins = AIHealthInsights(summary="s")
        d = ins.to_dict()
        assert "summary" in d
        assert "key_findings" in d
        assert "risk_factors" in d
        assert "protective_factors" in d
        assert "lifestyle_insights" in d
        assert "follow_up_suggestions" in d

    def test_to_dict_preserves_values(self):
        ins = AIHealthInsights(
            summary="Summary text.",
            key_findings=["F1", "F2"],
            risk_factors=["R1"],
        )
        d = ins.to_dict()
        assert d["summary"] == "Summary text."
        assert d["key_findings"] == ["F1", "F2"]
        assert d["risk_factors"] == ["R1"]
        assert d["protective_factors"] == []
