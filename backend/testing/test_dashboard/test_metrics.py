"""Unit tests for metrics.py - aligned to actual domain."""
import pytest
from datetime import datetime, timezone
from unittest.mock import MagicMock
from backend.analytics.metrics import (
    compute_patient_metrics, compute_screening_metrics, compute_risk_metrics,
    compute_ai_metrics, compute_recommendation_metrics, _safe_mean, _safe_ratio,
)

def make_patient(gender="male", age=35):
    p = MagicMock()
    p.gender = gender
    p.age = age
    p.full_name = "Test User"
    p.created_at = datetime.now(tz=timezone.utc)
    return p

def make_session(status="completed", started_at=None, completed_at=None, sid="s1", pid="p1"):
    s = MagicMock()
    s.id = sid
    s.patient_id = pid
    # status as enum-like object
    st = MagicMock()
    st.value = status
    s.status = st
    s.started_at = started_at or datetime.now(tz=timezone.utc)
    s.completed_at = completed_at or datetime.now(tz=timezone.utc)
    return s

def make_response(session_id="s1"):
    r = MagicMock()
    r.session_id = session_id
    return r

def make_assessment(total_score=50.0, risk_level="medium", session_id="s1"):
    a = MagicMock()
    a.total_score = total_score
    a.score = total_score  # fallback
    rl = MagicMock()
    rl.value = risk_level
    a.risk_level = rl
    a.session_id = session_id
    return a

def make_ai(confidence=0.85, provider="ollama"):
    a = MagicMock()
    a.ai_confidence = confidence
    a.confidence = confidence
    a.ai_provider = provider
    a.provider = provider
    return a

def make_recommendation(priority="high", title="Exercise daily"):
    r = MagicMock()
    pr = MagicMock()
    pr.value = priority
    r.priority = pr
    r.title = title
    r.description = "Do it"
    return r

class TestSafeMean:
    def test_normal(self): assert _safe_mean([10.0, 20.0, 30.0]) == 20.0
    def test_empty(self): assert _safe_mean([]) == 0.0
    def test_single(self): assert _safe_mean([42.0]) == 42.0

class TestSafeRatio:
    def test_normal(self): assert _safe_ratio(1, 4) == 0.25
    def test_zero_denom(self): assert _safe_ratio(5, 0) == 0.0

class TestPatientMetrics:
    def test_basic(self):
        m = compute_patient_metrics([make_patient("male", 30), make_patient("female", 45), make_patient("other", 60)])
        assert m.total_patients == 3 and m.male_count == 1 and m.female_count == 1 and m.other_gender_count == 1
        assert m.average_age == 45.0 and m.youngest_age == 30 and m.oldest_age == 60
    def test_empty(self):
        m = compute_patient_metrics([])
        assert m.total_patients == 0 and m.average_age == 0.0 and m.youngest_age is None
    def test_to_dict(self):
        d = compute_patient_metrics([make_patient()]).to_dict()
        assert "total_patients" in d and "average_age" in d

class TestScreeningMetrics:
    def test_completion_rate(self):
        m = compute_screening_metrics(
            [make_session("completed", sid="s1"), make_session("completed", sid="s2"), make_session("in_progress", sid="s3")],
            [make_response("s1"), make_response("s2")],
            [make_assessment(session_id="s1"), make_assessment(session_id="s2")])
        assert m.total_screenings == 3 and m.completed_screenings == 2
        assert abs(m.completion_rate - 2/3) < 0.001
    def test_empty(self):
        m = compute_screening_metrics([], [], [])
        assert m.total_screenings == 0 and m.completion_rate == 0.0
    def test_avg_score(self):
        m = compute_screening_metrics([make_session(sid="s1")], [], [make_assessment(total_score=70.0)])
        assert m.average_score == 70.0

class TestRiskMetrics:
    def test_distribution(self):
        m = compute_risk_metrics([make_assessment(20, "low"), make_assessment(50, "medium"), make_assessment(80, "high"), make_assessment(90, "high")])
        assert m.total_assessments == 4 and m.high_risk_count == 2 and abs(m.high_risk_pct - 0.5) < 0.001
    def test_empty(self):
        m = compute_risk_metrics([])
        assert m.total_assessments == 0 and m.average_risk == 0.0

class TestAIMetrics:
    def test_basic(self):
        m = compute_ai_metrics([make_ai(0.9, "ollama"), make_ai(0.8, "openai")], 10)
        assert m.total_ai_assessments == 2 and abs(m.ai_usage_pct - 0.2) < 0.001 and m.ollama_count == 1
    def test_empty(self):
        m = compute_ai_metrics([], 5)
        assert m.total_ai_assessments == 0

class TestRecommendationMetrics:
    def test_most_common(self):
        m = compute_recommendation_metrics([make_recommendation("high"), make_recommendation("high"), make_recommendation("low")], 2)
        assert m.total_recommendations == 3 and m.most_common_category == "high"
    def test_empty(self):
        m = compute_recommendation_metrics([], 0)
        assert m.total_recommendations == 0 and m.most_common_category is None