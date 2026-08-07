"""Unit tests for statistics.py"""
import pytest
from unittest.mock import MagicMock
from backend.analytics.statistics import (
    compute_risk_distribution, compute_gender_distribution, compute_age_distribution,
    compute_category_distribution, compute_recommendation_frequency, compute_statistics,
)

def make_assessment(risk_level="medium"):
    a = MagicMock()
    rl = MagicMock(); rl.value = risk_level
    a.risk_level = rl
    a.total_score = 50.0
    return a

def make_patient(gender="male", age=35):
    p = MagicMock(); p.gender = gender; p.age = age; return p

def make_recommendation(priority="high", title="Walk daily"):
    r = MagicMock()
    pr = MagicMock(); pr.value = priority
    r.priority = pr; r.title = title; r.description = "Do it"
    return r

class TestRiskDistribution:
    def test_counts(self):
        dist = compute_risk_distribution([make_assessment("low"), make_assessment("low"), make_assessment("medium"), make_assessment("high")])
        assert next(e for e in dist if e.label == "low").count == 2
    def test_empty(self): assert compute_risk_distribution([]) == ()
    def test_pct_sum(self):
        dist = compute_risk_distribution([make_assessment("low")] * 3 + [make_assessment("high")] * 7)
        assert abs(sum(e.pct for e in dist) - 1.0) < 0.001

class TestGenderDistribution:
    def test_basic(self):
        dist = compute_gender_distribution([make_patient("male"), make_patient("male"), make_patient("female")])
        assert next(e for e in dist if e.label == "male").count == 2
    def test_empty(self): assert compute_gender_distribution([]) == ()

class TestAgeDistribution:
    def test_buckets(self):
        dist = compute_age_distribution([make_patient(age=25), make_patient(age=55)])
        labels = [e.label for e in dist]
        assert "18-30" in labels and "46-60" in labels
    def test_none_age(self):
        p = MagicMock(); p.age = None; p.gender = "male"
        compute_age_distribution([p])

class TestCategoryDistribution:
    def test_counts(self):
        dist = compute_category_distribution([make_recommendation("high"), make_recommendation("high"), make_recommendation("low")])
        assert next(e for e in dist if e.label == "high").count == 2
    def test_empty(self): assert compute_category_distribution([]) == ()

class TestRecommendationFrequency:
    def test_top_n(self):
        dist = compute_recommendation_frequency([make_recommendation(title=f"Rec-{i%3}") for i in range(15)], top_n=2)
        assert len(dist) <= 2
    def test_empty(self): assert compute_recommendation_frequency([]) == ()

class TestComputeStatistics:
    def test_returns_stats(self):
        from backend.analytics.dto import StatisticsData
        stats = compute_statistics([make_patient()], [make_assessment()], [make_recommendation()])
        assert isinstance(stats, StatisticsData)