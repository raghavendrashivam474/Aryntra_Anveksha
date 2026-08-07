from __future__ import annotations
import pytest
from backend.domain.enums import RecommendationPriority, RiskLevel
from backend.domain.recommendation import Recommendation
from backend.services.recommendation_engine import generate_recommendations

class TestGenerateRecommendations:
    def test_low_risk_generates_recommendations(self):
        assert len(generate_recommendations("asmnt_001", RiskLevel.LOW)) > 0

    def test_medium_risk_generates_recommendations(self):
        assert len(generate_recommendations("asmnt_001", RiskLevel.MEDIUM)) > 0

    def test_high_risk_generates_recommendations(self):
        assert len(generate_recommendations("asmnt_001", RiskLevel.HIGH)) > 0

    def test_returns_recommendation_instances(self):
        for rec in generate_recommendations("asmnt_001", RiskLevel.LOW):
            assert isinstance(rec, Recommendation)

    def test_all_linked_to_assessment(self):
        for rec in generate_recommendations("asmnt_xyz", RiskLevel.MEDIUM):
            assert rec.assessment_id == "asmnt_xyz"

    def test_low_risk_has_low_priority(self):
        for rec in generate_recommendations("asmnt_001", RiskLevel.LOW):
            assert rec.priority == RecommendationPriority.LOW

    def test_medium_risk_has_medium_priority(self):
        for rec in generate_recommendations("asmnt_001", RiskLevel.MEDIUM):
            assert rec.priority == RecommendationPriority.MEDIUM

    def test_high_risk_has_high_priority(self):
        for rec in generate_recommendations("asmnt_001", RiskLevel.HIGH):
            assert rec.priority == RecommendationPriority.HIGH

    def test_each_recommendation_has_unique_id(self):
        recs = generate_recommendations("asmnt_001", RiskLevel.HIGH)
        ids  = [r.id for r in recs]
        assert len(ids) == len(set(ids))

    def test_each_recommendation_has_non_empty_title(self):
        for rec in generate_recommendations("asmnt_001", RiskLevel.MEDIUM):
            assert len(rec.title) > 0

    def test_each_recommendation_has_non_empty_description(self):
        for rec in generate_recommendations("asmnt_001", RiskLevel.MEDIUM):
            assert len(rec.description) > 0

    def test_invalid_risk_level_raises(self):
        with pytest.raises((ValueError, AttributeError)):
            generate_recommendations("asmnt_001", "high")
