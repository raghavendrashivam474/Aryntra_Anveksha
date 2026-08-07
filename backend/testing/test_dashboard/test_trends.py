"""Unit tests for trends.py"""
import pytest
from datetime import datetime, timezone
from unittest.mock import MagicMock
from backend.analytics.trends import (
    compute_screenings_per_day, compute_new_patients_per_day,
    compute_average_score_trend, compute_risk_trend, compute_ai_usage_trend, compute_trends,
)
from backend.analytics.dto import TrendMetrics

def _now(): return datetime.now(tz=timezone.utc)

def make_session(sid="s1", started_at=None, status="completed"):
    s = MagicMock(); s.id = sid
    st = MagicMock(); st.value = status; s.status = st
    s.started_at = started_at or _now()
    s.created_at = s.started_at
    return s

def make_patient(created_at=None):
    p = MagicMock(); p.created_at = created_at or _now(); return p

def make_assessment(session_id="s1", total_score=60.0, risk_level="medium"):
    a = MagicMock(); a.session_id = session_id; a.total_score = total_score
    rl = MagicMock(); rl.value = risk_level; a.risk_level = rl
    return a

def make_ai(session_id="s1"):
    a = MagicMock(); a.session_id = session_id; return a

class TestScreeningsPerDay:
    def test_length(self): assert len(compute_screenings_per_day([make_session()], days=7)) == 7
    def test_today(self): assert compute_screenings_per_day([make_session(started_at=_now())], days=7)[-1].value == 1.0
    def test_empty(self): assert all(p.value == 0.0 for p in compute_screenings_per_day([], days=7))
    def test_iso(self): assert len(compute_screenings_per_day([], days=3)[0].date) == 10

class TestNewPatientsPerDay:
    def test_length(self): assert len(compute_new_patients_per_day([], days=14)) == 14
    def test_today(self): assert compute_new_patients_per_day([make_patient(_now())], days=7)[-1].value == 1.0

class TestAverageScoreTrend:
    def test_score(self):
        r = compute_average_score_trend([make_session("s1", _now())], [make_assessment("s1", 75.0)], days=7)
        assert r[-1].value == 75.0
    def test_empty(self): assert all(p.value == 0.0 for p in compute_average_score_trend([], [], days=7))

class TestRiskTrend:
    def test_proportion(self):
        r = compute_risk_trend(
            [make_session("s1", _now()), make_session("s2", _now())],
            [make_assessment("s1", risk_level="high"), make_assessment("s2", risk_level="low")], days=7)
        assert abs(r[-1].value - 0.5) < 0.001

class TestAIUsageTrend:
    def test_all_ai(self):
        r = compute_ai_usage_trend([make_session("s1", _now())], [make_ai("s1")], days=7)
        assert r[-1].value == 1.0
    def test_no_ai(self):
        r = compute_ai_usage_trend([make_session("s1", _now())], [], days=7)
        assert r[-1].value == 0.0

class TestComputeTrends:
    def test_type_and_length(self):
        t = compute_trends([], [], [], [], days=7)
        assert isinstance(t, TrendMetrics) and len(t.screenings_per_day) == 7