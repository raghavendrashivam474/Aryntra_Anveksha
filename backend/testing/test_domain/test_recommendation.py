"""
test_recommendation.py
----------------------
Unit tests for backend.domain.recommendation.Recommendation
"""

from __future__ import annotations

import pytest

from backend.domain.recommendation import Recommendation
from backend.domain.enums import RecommendationPriority


def make_recommendation(**overrides) -> Recommendation:
    defaults = {
        "id": "rec_001",
        "assessment_id": "asmnt_001",
        "title": "Schedule a GP appointment",
        "description": "Please book an appointment with your GP within two weeks.",
        "priority": RecommendationPriority.MEDIUM,
    }
    defaults.update(overrides)
    return Recommendation(**defaults)


class TestRecommendationValidConstruction:

    def test_basic_construction(self):
        r = make_recommendation()
        assert r.id == "rec_001"
        assert r.assessment_id == "asmnt_001"
        assert r.title == "Schedule a GP appointment"
        assert r.priority == RecommendationPriority.MEDIUM

    def test_all_priorities(self):
        for priority in RecommendationPriority:
            r = make_recommendation(priority=priority)
            assert r.priority == priority


class TestRecommendationValidation:

    def test_empty_id_raises(self):
        with pytest.raises(ValueError, match="id"):
            make_recommendation(id="")

    def test_empty_assessment_id_raises(self):
        with pytest.raises(ValueError, match="assessment_id"):
            make_recommendation(assessment_id="")

    def test_empty_title_raises(self):
        with pytest.raises(ValueError, match="title"):
            make_recommendation(title="")

    def test_title_over_200_chars_raises(self):
        with pytest.raises(ValueError, match="title"):
            make_recommendation(title="T" * 201)

    def test_title_exactly_200_chars_valid(self):
        r = make_recommendation(title="T" * 200)
        assert len(r.title) == 200

    def test_empty_description_raises(self):
        with pytest.raises(ValueError, match="description"):
            make_recommendation(description="")

    def test_description_over_5000_chars_raises(self):
        with pytest.raises(ValueError, match="description"):
            make_recommendation(description="D" * 5001)

    def test_description_exactly_5000_chars_valid(self):
        r = make_recommendation(description="D" * 5000)
        assert len(r.description) == 5000

    def test_invalid_priority_string_raises(self):
        with pytest.raises(ValueError, match="priority"):
            make_recommendation(priority="high")

    def test_none_priority_raises(self):
        with pytest.raises(ValueError, match="priority"):
            make_recommendation(priority=None)


class TestRecommendationBehaviour:

    def test_is_urgent_true_for_high(self):
        r = make_recommendation(priority=RecommendationPriority.HIGH)
        assert r.is_urgent() is True

    def test_is_urgent_false_for_medium(self):
        r = make_recommendation(priority=RecommendationPriority.MEDIUM)
        assert r.is_urgent() is False

    def test_is_urgent_false_for_low(self):
        r = make_recommendation(priority=RecommendationPriority.LOW)
        assert r.is_urgent() is False

    def test_to_dict_keys(self):
        r = make_recommendation()
        d = r.to_dict()
        expected = {
            "id", "assessment_id", "title", "description", "priority",
        }
        assert set(d.keys()) == expected

    def test_to_dict_priority_is_string(self):
        r = make_recommendation(priority=RecommendationPriority.HIGH)
        d = r.to_dict()
        assert d["priority"] == "high"

    def test_repr_contains_priority_and_title(self):
        r = make_recommendation()
        rep = repr(r)
        assert "rec_001" in rep
        assert "medium" in rep
