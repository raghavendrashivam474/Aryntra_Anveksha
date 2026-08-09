"""Tests for audit enum controlled vocabularies."""

from __future__ import annotations

import pytest

from backend.audit.enums import AuditAction, AuditActorType, AuditOutcome, AuditResourceType


class TestAuditAction:
    def test_all_patient_actions_exist(self):
        for name in ("PATIENT_CREATED", "PATIENT_VIEWED", "PATIENT_UPDATED", "PATIENT_DELETED"):
            assert AuditAction(name).value == name

    def test_all_screening_actions_exist(self):
        for name in ("SCREENING_CREATED", "SCREENING_STARTED", "RESPONSE_SUBMITTED",
                     "SCREENING_COMPLETED", "SCREENING_ABANDONED"):
            assert AuditAction(name).value == name

    def test_all_assessment_actions_exist(self):
        for name in ("ASSESSMENT_GENERATED", "AI_ASSESSMENT_GENERATED", "AI_ASSESSMENT_FAILED"):
            assert AuditAction(name).value == name

    def test_recommendations_action_exists(self):
        assert AuditAction("RECOMMENDATIONS_GENERATED").value == "RECOMMENDATIONS_GENERATED"

    def test_report_actions_exist(self):
        assert AuditAction("REPORT_GENERATED").value == "REPORT_GENERATED"
        assert AuditAction("REPORT_EXPORTED").value == "REPORT_EXPORTED"

    def test_auth_actions_exist(self):
        for name in ("LOGIN_SUCCESS", "LOGIN_FAILED", "LOGOUT"):
            assert AuditAction(name).value == name

    def test_invalid_action_raises(self):
        with pytest.raises(ValueError):
            AuditAction("NOT_A_REAL_ACTION")

    def test_is_string_enum(self):
        assert isinstance(AuditAction.PATIENT_CREATED, str)


class TestAuditActorType:
    def test_all_types_exist(self):
        for name in ("USER", "SYSTEM", "AI_PROVIDER", "ADMIN", "CLINICIAN", "VIEWER"):
            assert AuditActorType(name).value == name

    def test_invalid_raises(self):
        with pytest.raises(ValueError):
            AuditActorType("ROBOT")

    def test_is_string_enum(self):
        assert isinstance(AuditActorType.SYSTEM, str)


class TestAuditResourceType:
    def test_all_types_exist(self):
        for name in ("PATIENT", "SCREENING", "ASSESSMENT", "REPORT", "SYSTEM"):
            assert AuditResourceType(name).value == name

    def test_invalid_raises(self):
        with pytest.raises(ValueError):
            AuditResourceType("MEDICATION")

    def test_is_string_enum(self):
        assert isinstance(AuditResourceType.PATIENT, str)


class TestAuditOutcome:
    def test_all_outcomes_exist(self):
        for name in ("SUCCESS", "FAILURE", "PARTIAL"):
            assert AuditOutcome(name).value == name

    def test_invalid_raises(self):
        with pytest.raises(ValueError):
            AuditOutcome("UNKNOWN")

    def test_is_string_enum(self):
        assert isinstance(AuditOutcome.SUCCESS, str)
