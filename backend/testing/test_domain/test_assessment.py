"""
test_assessment.py
------------------
Unit tests for backend.domain.assessment

Tests cover:
    - classify_risk() threshold logic
    - RiskAssessment construction
    - RiskAssessment.create() factory
    - Domain behaviour methods
    - Edge cases at threshold boundaries
"""

from __future__ import annotations

import pytest

from backend.domain.assessment import (
    RiskAssessment,
    classify_risk,
    RISK_THRESHOLD_LOW_MAX,
    RISK_THRESHOLD_MEDIUM_MAX,
)
from backend.domain.enums import RiskLevel


# ---------------------------------------------------------------------------
# classify_risk()
# ---------------------------------------------------------------------------

class TestClassifyRisk:

    def test_zero_is_low(self):
        assert classify_risk(0.0) == RiskLevel.LOW

    def test_low_max_boundary_is_low(self):
        assert classify_risk(RISK_THRESHOLD_LOW_MAX) == RiskLevel.LOW

    def test_just_above_low_is_medium(self):
        assert classify_risk(RISK_THRESHOLD_LOW_MAX + 0.1) == RiskLevel.MEDIUM

    def test_medium_max_boundary_is_medium(self):
        assert classify_risk(RISK_THRESHOLD_MEDIUM_MAX) == RiskLevel.MEDIUM

    def test_just_above_medium_is_high(self):
        assert classify_risk(RISK_THRESHOLD_MEDIUM_MAX + 0.1) == RiskLevel.HIGH

    def test_large_score_is_high(self):
        assert classify_risk(1000.0) == RiskLevel.HIGH

    def test_integer_score_accepted(self):
        assert classify_risk(10) == RiskLevel.LOW

    def test_negative_score_raises(self):
        with pytest.raises(ValueError, match="non-negative"):
            classify_risk(-1.0)

    def test_string_score_raises(self):
        with pytest.raises(ValueError, match="numeric"):
            classify_risk("high")

    def test_bool_score_raises(self):
        with pytest.raises(ValueError, match="numeric"):
            classify_risk(True)

    def test_none_score_raises(self):
        with pytest.raises(ValueError):
            classify_risk(None)

    # Concrete threshold values (documents the current thresholds)
    def test_threshold_low_max_value(self):
        assert RISK_THRESHOLD_LOW_MAX == 25.0

    def test_threshold_medium_max_value(self):
        assert RISK_THRESHOLD_MEDIUM_MAX == 60.0

    # Specific score examples from the brief
    def test_score_10_is_low(self):
        assert classify_risk(10.0) == RiskLevel.LOW

    def test_score_45_is_medium(self):
        assert classify_risk(45.0) == RiskLevel.MEDIUM

    def test_score_75_is_high(self):
        assert classify_risk(75.0) == RiskLevel.HIGH


# ---------------------------------------------------------------------------
# RiskAssessment construction
# ---------------------------------------------------------------------------

def make_assessment(**overrides) -> RiskAssessment:
    defaults = {
        "id": "asmnt_001",
        "session_id": "ses_001",
        "total_score": 30.0,
        "risk_level": RiskLevel.MEDIUM,
    }
    defaults.update(overrides)
    return RiskAssessment(**defaults)


class TestRiskAssessmentValidConstruction:

    def test_basic_construction(self):
        a = make_assessment()
        assert a.id == "asmnt_001"
        assert a.session_id == "ses_001"
        assert a.total_score == 30.0
        assert a.risk_level == RiskLevel.MEDIUM

    def test_generated_at_is_set(self):
        from datetime import datetime
        a = make_assessment()
        assert isinstance(a.generated_at, datetime)

    def test_generated_at_is_utc(self):
        a = make_assessment()
        assert a.generated_at.tzinfo is not None

    def test_score_zero_valid(self):
        a = make_assessment(total_score=0.0, risk_level=RiskLevel.LOW)
        assert a.total_score == 0.0


class TestRiskAssessmentValidation:

    def test_empty_id_raises(self):
        with pytest.raises(ValueError, match="id"):
            make_assessment(id="")

    def test_empty_session_id_raises(self):
        with pytest.raises(ValueError, match="session_id"):
            make_assessment(session_id="")

    def test_negative_total_score_raises(self):
        with pytest.raises(ValueError, match="total_score"):
            make_assessment(total_score=-1.0)

    def test_bool_total_score_raises(self):
        with pytest.raises(ValueError, match="total_score"):
            make_assessment(total_score=True)

    def test_string_total_score_raises(self):
        with pytest.raises(ValueError, match="total_score"):
            make_assessment(total_score="30")

    def test_invalid_risk_level_raises(self):
        with pytest.raises(ValueError, match="risk_level"):
            make_assessment(risk_level="medium")


# ---------------------------------------------------------------------------
# RiskAssessment.create() factory
# ---------------------------------------------------------------------------

class TestRiskAssessmentCreate:

    def test_create_low_risk(self):
        a = RiskAssessment.create(
            id="asmnt_001",
            session_id="ses_001",
            total_score=10.0,
        )
        assert a.risk_level == RiskLevel.LOW

    def test_create_medium_risk(self):
        a = RiskAssessment.create(
            id="asmnt_002",
            session_id="ses_002",
            total_score=45.0,
        )
        assert a.risk_level == RiskLevel.MEDIUM

    def test_create_high_risk(self):
        a = RiskAssessment.create(
            id="asmnt_003",
            session_id="ses_003",
            total_score=75.0,
        )
        assert a.risk_level == RiskLevel.HIGH

    def test_create_at_low_boundary(self):
        a = RiskAssessment.create(
            id="asmnt_004",
            session_id="ses_004",
            total_score=RISK_THRESHOLD_LOW_MAX,
        )
        assert a.risk_level == RiskLevel.LOW

    def test_create_at_medium_boundary(self):
        a = RiskAssessment.create(
            id="asmnt_005",
            session_id="ses_005",
            total_score=RISK_THRESHOLD_MEDIUM_MAX,
        )
        assert a.risk_level == RiskLevel.MEDIUM

    def test_create_returns_risk_assessment_instance(self):
        a = RiskAssessment.create(
            id="asmnt_006",
            session_id="ses_006",
            total_score=20.0,
        )
        assert isinstance(a, RiskAssessment)

    def test_create_with_negative_score_raises(self):
        with pytest.raises(ValueError):
            RiskAssessment.create(
                id="asmnt_007",
                session_id="ses_007",
                total_score=-5.0,
            )


# ---------------------------------------------------------------------------
# Domain behaviour
# ---------------------------------------------------------------------------

class TestRiskAssessmentBehaviour:

    def test_is_high_risk_true(self):
        a = make_assessment(total_score=80.0, risk_level=RiskLevel.HIGH)
        assert a.is_high_risk() is True

    def test_is_high_risk_false(self):
        a = make_assessment(total_score=30.0, risk_level=RiskLevel.MEDIUM)
        assert a.is_high_risk() is False

    def test_is_low_risk_true(self):
        a = make_assessment(total_score=10.0, risk_level=RiskLevel.LOW)
        assert a.is_low_risk() is True

    def test_is_low_risk_false_for_high(self):
        a = make_assessment(total_score=80.0, risk_level=RiskLevel.HIGH)
        assert a.is_low_risk() is False

    def test_to_dict_keys(self):
        a = make_assessment()
        d = a.to_dict()
        expected = {
            "id", "session_id", "total_score", "risk_level", "generated_at",
        }
        assert set(d.keys()) == expected

    def test_to_dict_risk_level_is_string(self):
        a = make_assessment()
        d = a.to_dict()
        assert d["risk_level"] == "medium"

    def test_to_dict_generated_at_is_iso_string(self):
        a = make_assessment()
        d = a.to_dict()
        assert isinstance(d["generated_at"], str)
        assert "T" in d["generated_at"]
