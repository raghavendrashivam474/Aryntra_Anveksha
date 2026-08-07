"""
test_screening.py
-----------------
Unit tests for backend.domain.screening.ScreeningSession
"""

from __future__ import annotations

import pytest

from backend.domain.screening import ScreeningSession
from backend.domain.enums import RiskLevel, SessionStatus


def make_session(**overrides) -> ScreeningSession:
    defaults = {
        "id": "ses_001",
        "patient_id": "pat_001",
    }
    defaults.update(overrides)
    return ScreeningSession(**defaults)


# ---------------------------------------------------------------------------
# Valid construction
# ---------------------------------------------------------------------------

class TestScreeningSessionValidConstruction:

    def test_default_status_is_in_progress(self):
        s = make_session()
        assert s.status == SessionStatus.IN_PROGRESS

    def test_completed_at_is_none_on_creation(self):
        s = make_session()
        assert s.completed_at is None

    def test_overall_score_is_none_on_creation(self):
        s = make_session()
        assert s.overall_score is None

    def test_risk_level_is_none_on_creation(self):
        s = make_session()
        assert s.risk_level is None

    def test_started_at_is_set(self):
        from datetime import datetime
        s = make_session()
        assert isinstance(s.started_at, datetime)

    def test_is_in_progress_returns_true(self):
        s = make_session()
        assert s.is_in_progress() is True

    def test_is_complete_returns_false_initially(self):
        s = make_session()
        assert s.is_complete() is False


# ---------------------------------------------------------------------------
# Validation failures
# ---------------------------------------------------------------------------

class TestScreeningSessionValidation:

    def test_empty_id_raises(self):
        with pytest.raises(ValueError, match="id"):
            make_session(id="")

    def test_empty_patient_id_raises(self):
        with pytest.raises(ValueError, match="patient_id"):
            make_session(patient_id="")

    def test_invalid_status_raises(self):
        with pytest.raises(ValueError, match="status"):
            make_session(status="invalid")

    def test_negative_overall_score_raises(self):
        with pytest.raises(ValueError, match="overall_score"):
            make_session(overall_score=-1.0)

    def test_non_numeric_overall_score_raises(self):
        with pytest.raises(ValueError, match="overall_score"):
            make_session(overall_score="high")


# ---------------------------------------------------------------------------
# complete()
# ---------------------------------------------------------------------------

class TestScreeningSessionComplete:

    def test_complete_sets_status(self):
        s = make_session()
        s.complete(overall_score=30.0, risk_level=RiskLevel.MEDIUM)
        assert s.status == SessionStatus.COMPLETED

    def test_complete_sets_overall_score(self):
        s = make_session()
        s.complete(overall_score=30.0, risk_level=RiskLevel.MEDIUM)
        assert s.overall_score == 30.0

    def test_complete_sets_risk_level(self):
        s = make_session()
        s.complete(overall_score=30.0, risk_level=RiskLevel.MEDIUM)
        assert s.risk_level == RiskLevel.MEDIUM

    def test_complete_sets_completed_at(self):
        s = make_session()
        s.complete(overall_score=30.0, risk_level=RiskLevel.MEDIUM)
        assert s.completed_at is not None

    def test_complete_sets_is_complete_true(self):
        s = make_session()
        s.complete(overall_score=30.0, risk_level=RiskLevel.MEDIUM)
        assert s.is_complete() is True

    def test_complete_twice_raises(self):
        s = make_session()
        s.complete(overall_score=30.0, risk_level=RiskLevel.MEDIUM)
        with pytest.raises(ValueError, match="IN_PROGRESS"):
            s.complete(overall_score=10.0, risk_level=RiskLevel.LOW)

    def test_complete_with_zero_score(self):
        s = make_session()
        s.complete(overall_score=0.0, risk_level=RiskLevel.LOW)
        assert s.overall_score == 0.0

    def test_complete_with_negative_score_raises(self):
        s = make_session()
        with pytest.raises(ValueError, match="non-negative"):
            s.complete(overall_score=-5.0, risk_level=RiskLevel.LOW)

    def test_complete_with_invalid_risk_level_raises(self):
        s = make_session()
        with pytest.raises(ValueError, match="RiskLevel"):
            s.complete(overall_score=30.0, risk_level="medium")


# ---------------------------------------------------------------------------
# abandon()
# ---------------------------------------------------------------------------

class TestScreeningSessionAbandon:

    def test_abandon_sets_status(self):
        s = make_session()
        s.abandon()
        assert s.status == SessionStatus.ABANDONED

    def test_abandon_sets_completed_at(self):
        s = make_session()
        s.abandon()
        assert s.completed_at is not None

    def test_abandon_completed_session_raises(self):
        s = make_session()
        s.complete(overall_score=30.0, risk_level=RiskLevel.MEDIUM)
        with pytest.raises(ValueError, match="IN_PROGRESS"):
            s.abandon()

    def test_abandon_twice_raises(self):
        s = make_session()
        s.abandon()
        with pytest.raises(ValueError, match="IN_PROGRESS"):
            s.abandon()


# ---------------------------------------------------------------------------
# duration_seconds()
# ---------------------------------------------------------------------------

class TestScreeningSessionDuration:

    def test_duration_none_when_not_complete(self):
        s = make_session()
        assert s.duration_seconds() is None

    def test_duration_is_non_negative_after_complete(self):
        s = make_session()
        s.complete(overall_score=10.0, risk_level=RiskLevel.LOW)
        assert s.duration_seconds() >= 0.0


# ---------------------------------------------------------------------------
# to_dict()
# ---------------------------------------------------------------------------

class TestScreeningSessionToDict:

    def test_to_dict_keys(self):
        s = make_session()
        d = s.to_dict()
        expected = {
            "id", "patient_id", "started_at", "completed_at",
            "status", "overall_score", "risk_level",
        }
        assert set(d.keys()) == expected

    def test_to_dict_status_is_string(self):
        s = make_session()
        d = s.to_dict()
        assert d["status"] == "in_progress"

    def test_to_dict_after_complete(self):
        s = make_session()
        s.complete(overall_score=45.0, risk_level=RiskLevel.MEDIUM)
        d = s.to_dict()
        assert d["status"] == "completed"
        assert d["overall_score"] == 45.0
        assert d["risk_level"] == "medium"
        assert d["completed_at"] is not None
