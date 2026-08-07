"""
backend/testing/test_decision_engine/test_merger.py

Tests for the recommendation merger.
"""

import pytest

from backend.decision_engine.merger import merge_recommendations
from backend.domain.ai_assessment import EnhancedRecommendation
from backend.services.ai_service import AIAnalysisResult


def make_ai_result(recommendations=None, success=True) -> AIAnalysisResult:
    return AIAnalysisResult(
        explanation="Test explanation",
        observations=["Obs 1"],
        recommendations=recommendations if recommendations is not None
                        else ["AI Rec 1", "AI Rec 2"],
        confidence=0.8,
        reasoning="Test reasoning",
        provider="mock",
        model="mock-model",
        success=success,
    )


_DETERMINISTIC = [
    "Consult your doctor.",
    "Exercise regularly.",
    "Maintain a balanced diet.",
]


class TestMergeRecommendations:
    def test_returns_list(self):
        assert isinstance(merge_recommendations(_DETERMINISTIC, make_ai_result()), list)

    def test_all_items_are_enhanced_recommendations(self):
        result = merge_recommendations(_DETERMINISTIC, make_ai_result())
        for item in result:
            assert isinstance(item, EnhancedRecommendation)

    def test_ai_recommendations_first(self):
        result = merge_recommendations(
            _DETERMINISTIC, make_ai_result(recommendations=["AI Rec"])
        )
        assert result[0].source == "ai"

    def test_deterministic_follow_ai(self):
        result = merge_recommendations(
            _DETERMINISTIC, make_ai_result(recommendations=["AI Rec"])
        )
        sources = [r.source for r in result]
        assert sources.index("ai") < sources.index("deterministic")

    def test_fallback_only_deterministic_when_ai_failed(self):
        result = merge_recommendations(_DETERMINISTIC, make_ai_result(success=False))
        assert all(r.source == "deterministic" for r in result)
        assert len(result) == len(_DETERMINISTIC)

    def test_fallback_when_ai_result_none(self):
        result = merge_recommendations(_DETERMINISTIC, None)
        assert all(r.source == "deterministic" for r in result)

    def test_deduplication(self):
        shared = "Consult your doctor."
        result = merge_recommendations(
            [shared] + _DETERMINISTIC[1:],
            make_ai_result(recommendations=[shared, "AI unique rec"]),
        )
        texts = [r.text.lower() for r in result]
        assert texts.count(shared.lower()) == 1

    def test_max_total_respected(self):
        result = merge_recommendations(
            _DETERMINISTIC,
            make_ai_result(recommendations=[f"AI Rec {i}" for i in range(10)]),
            max_total=4,
        )
        assert len(result) <= 4

    def test_priority_monotonically_increasing(self):
        result = merge_recommendations(_DETERMINISTIC, make_ai_result())
        priorities = [r.priority for r in result]
        assert priorities == sorted(priorities)

    def test_empty_ai_recommendations_uses_deterministic(self):
        result = merge_recommendations(
            _DETERMINISTIC, make_ai_result(recommendations=[])
        )
        det_recs = [r for r in result if r.source == "deterministic"]
        assert len(det_recs) > 0
