"""Integration tests for DashboardService."""
import json
import pytest
from datetime import datetime, timezone
from unittest.mock import MagicMock
from backend.analytics.dashboard import DashboardService
from backend.analytics.dto import DashboardData, DashboardExport

def _p(pid="p1", gender="male", age=35):
    p = MagicMock(); p.id=pid; p.gender=gender; p.age=age
    p.full_name="Test User"; p.created_at=datetime.now(tz=timezone.utc); return p

def _s(sid="s1", pid="p1", status="completed"):
    s = MagicMock(); s.id=sid; s.patient_id=pid
    st = MagicMock(); st.value = status; s.status = st
    s.started_at=datetime.now(tz=timezone.utc); s.completed_at=datetime.now(tz=timezone.utc)
    s.created_at=s.started_at; return s

def _a(sid="s1", score=65.0, risk="medium"):
    a = MagicMock(); a.session_id=sid; a.total_score=score; a.score=score
    rl = MagicMock(); rl.value = risk; a.risk_level = rl; return a

def _resp(sid="s1"):
    r = MagicMock(); r.session_id=sid; return r

def _rec(priority="high", title="Walk 30 min"):
    r = MagicMock()
    pr = MagicMock(); pr.value = priority; r.priority = pr
    r.title=title; r.description="Do it"; return r

def _repo(*items):
    repo = MagicMock(); repo.get_all.return_value = list(items); return repo

def _svc(patients=None, sessions=None, responses=None, assessments=None, recs=None, ai=None):
    return DashboardService(
        patient_repo=_repo(*(patients or [])), session_repo=_repo(*(sessions or [])),
        response_repo=_repo(*(responses or [])), assessment_repo=_repo(*(assessments or [])),
        recommendation_repo=_repo(*(recs or [])), ai_assessment_repo=_repo(*(ai or [])),
    )

class TestGetDashboard:
    def test_returns_type(self): assert isinstance(_svc().get_dashboard(), DashboardData)
    def test_empty_db(self):
        d = _svc().get_dashboard()
        assert d.summary.total_patients == 0 and d.summary.total_screenings == 0
    def test_single(self):
        d = _svc([_p()], [_s()], [_resp()], [_a()], [_rec()]).get_dashboard()
        assert d.summary.total_patients == 1 and d.summary.completion_rate == 1.0
    def test_high_risk_pct(self):
        d = _svc([_p(f"p{i}") for i in range(3)], [_s(f"s{i}", f"p{i}") for i in range(3)],
                 assessments=[_a("s0", risk="high"), _a("s1", risk="low"), _a("s2", risk="low")]).get_dashboard()
        assert abs(d.summary.high_risk_pct - 1/3) < 0.01
    def test_serialisable(self):
        d = _svc([_p()], [_s()], assessments=[_a()]).get_dashboard()
        assert len(json.dumps(d.to_dict(), default=str)) > 0
    def test_recent_cap(self):
        d = _svc([_p(f"p{i}") for i in range(20)], [_s(f"s{i}", f"p{i}") for i in range(20)]).get_dashboard()
        assert len(d.recent_screenings) <= 10
    def test_repos_called_once(self):
        pr = _repo(_p()); sr = _repo(_s())
        DashboardService(pr, sr, _repo(), _repo(), _repo()).get_dashboard()
        pr.get_all.assert_called_once(); sr.get_all.assert_called_once()

class TestGetExport:
    def test_returns_type(self):
        e = _svc([_p()], [_s()], assessments=[_a()]).get_export()
        assert isinstance(e, DashboardExport) and "raw_rows" in e.to_dict()