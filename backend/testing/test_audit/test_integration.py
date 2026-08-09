"""
Integration tests: verify that real workflow actions produce real audit events.

These tests use the actual ScreeningService + real SQLite in-memory database.
They rely on the same db_session / screening_service fixtures from conftest.py.
"""

from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from backend.audit.enums import AuditAction, AuditActorType, AuditOutcome, AuditResourceType
from backend.audit.repository import AuditRepository
from backend.audit.service import AuditService
from backend.services.screening_service import ScreeningService


def audit_svc(db_session: Session) -> AuditService:
    return AuditService(AuditRepository(db_session))


# ---------------------------------------------------------------------------
# Patient creation produces audit event
# ---------------------------------------------------------------------------

class TestPatientAuditIntegration:
    def test_create_patient_records_audit_event(
        self, screening_service: ScreeningService, db_session: Session
    ):
        patient = screening_service.create_patient(
            full_name="Audit Test Patient", age=30, gender="female"
        )
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.PATIENT, patient.id)
        assert len(events) >= 1
        actions = [e.action for e in events]
        assert AuditAction.PATIENT_CREATED in actions

    def test_create_patient_audit_has_correct_actor(
        self, screening_service: ScreeningService, db_session: Session
    ):
        patient = screening_service.create_patient("Audit Actor", 25, "male")
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.PATIENT, patient.id)
        created_events = [e for e in events if e.action == AuditAction.PATIENT_CREATED]
        assert created_events[0].actor.actor_type == AuditActorType.SYSTEM

    def test_create_patient_audit_outcome_is_success(
        self, screening_service: ScreeningService, db_session: Session
    ):
        patient = screening_service.create_patient("Success Patient", 40, "other")
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.PATIENT, patient.id)
        created = [e for e in events if e.action == AuditAction.PATIENT_CREATED][0]
        assert created.outcome == AuditOutcome.SUCCESS


# ---------------------------------------------------------------------------
# Screening creation produces audit event
# ---------------------------------------------------------------------------

class TestScreeningAuditIntegration:
    def test_create_screening_records_audit_event(
        self,
        screening_service: ScreeningService,
        sample_patient,
        db_session: Session,
    ):
        session = screening_service.create_screening(sample_patient.id)
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.SCREENING, session.id)
        assert len(events) >= 1
        actions = [e.action for e in events]
        assert AuditAction.SCREENING_CREATED in actions

    def test_create_screening_audit_metadata_has_patient_id(
        self,
        screening_service: ScreeningService,
        sample_patient,
        db_session: Session,
    ):
        session = screening_service.create_screening(sample_patient.id)
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.SCREENING, session.id)
        created = [e for e in events if e.action == AuditAction.SCREENING_CREATED][0]
        assert created.metadata.get("patient_id") == sample_patient.id


# ---------------------------------------------------------------------------
# Submit response produces audit event
# ---------------------------------------------------------------------------

class TestResponseAuditIntegration:
    def test_submit_response_records_audit_event(
        self,
        screening_service: ScreeningService,
        sample_screening,
        seeded_questions,
        db_session: Session,
    ):
        q = seeded_questions[0]
        screening_service.submit_response(
            session_id=sample_screening.id,
            question_id=q.id,
            answer="yes",
        )
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.SCREENING, sample_screening.id)
        actions = [e.action for e in events]
        assert AuditAction.RESPONSE_SUBMITTED in actions

    def test_submit_response_metadata_has_question_id(
        self,
        screening_service: ScreeningService,
        sample_screening,
        seeded_questions,
        db_session: Session,
    ):
        q = seeded_questions[0]
        screening_service.submit_response(
            session_id=sample_screening.id,
            question_id=q.id,
            answer="yes",
        )
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.SCREENING, sample_screening.id)
        response_events = [e for e in events if e.action == AuditAction.RESPONSE_SUBMITTED]
        assert response_events[0].metadata.get("question_id") == q.id


# ---------------------------------------------------------------------------
# Complete screening produces full audit trail
# ---------------------------------------------------------------------------

class TestCompleteScreeningAuditIntegration:
    def _complete_full_screening(self, screening_service, sample_patient, seeded_questions):
        """Helper: create + answer all questions + complete."""
        session = screening_service.create_screening(sample_patient.id)
        for q in seeded_questions:
            screening_service.submit_response(
                session_id=session.id,
                question_id=q.id,
                answer="yes",
            )
        result = screening_service.complete_screening(session.id)
        return session, result

    def test_complete_screening_records_screening_completed(
        self,
        screening_service: ScreeningService,
        sample_patient,
        seeded_questions,
        db_session: Session,
    ):
        session, _ = self._complete_full_screening(
            screening_service, sample_patient, seeded_questions
        )
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.SCREENING, session.id)
        actions = [e.action for e in events]
        assert AuditAction.SCREENING_COMPLETED in actions

    def test_complete_screening_records_assessment_generated(
        self,
        screening_service: ScreeningService,
        sample_patient,
        seeded_questions,
        db_session: Session,
    ):
        _, result = self._complete_full_screening(
            screening_service, sample_patient, seeded_questions
        )
        assessment_id = result["assessment"].id
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.ASSESSMENT, assessment_id)
        actions = [e.action for e in events]
        assert AuditAction.ASSESSMENT_GENERATED in actions

    def test_complete_screening_records_recommendations_generated(
        self,
        screening_service: ScreeningService,
        sample_patient,
        seeded_questions,
        db_session: Session,
    ):
        _, result = self._complete_full_screening(
            screening_service, sample_patient, seeded_questions
        )
        assessment_id = result["assessment"].id
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.ASSESSMENT, assessment_id)
        actions = [e.action for e in events]
        assert AuditAction.RECOMMENDATIONS_GENERATED in actions

    def test_complete_screening_records_ai_event(
        self,
        screening_service: ScreeningService,
        sample_patient,
        seeded_questions,
        db_session: Session,
    ):
        session, result = self._complete_full_screening(
            screening_service, sample_patient, seeded_questions
        )
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.SCREENING, session.id)
        actions = [e.action for e in events]
        # Either AI succeeded or failed — one of these must be present
        assert (
            AuditAction.AI_ASSESSMENT_GENERATED in actions
            or AuditAction.AI_ASSESSMENT_FAILED in actions
        )

    def test_complete_screening_correlation_id_links_events(
        self,
        screening_service: ScreeningService,
        sample_patient,
        seeded_questions,
        db_session: Session,
    ):
        session, _ = self._complete_full_screening(
            screening_service, sample_patient, seeded_questions
        )
        svc = audit_svc(db_session)
        correlated = svc.find_by_correlation(session.id)
        # At minimum: SCREENING_COMPLETED + ASSESSMENT_GENERATED + RECOMMENDATIONS_GENERATED + AI event
        assert len(correlated) >= 4

    def test_complete_screening_metadata_has_risk_level(
        self,
        screening_service: ScreeningService,
        sample_patient,
        seeded_questions,
        db_session: Session,
    ):
        session, _ = self._complete_full_screening(
            screening_service, sample_patient, seeded_questions
        )
        svc = audit_svc(db_session)
        events = svc.find_by_resource(AuditResourceType.SCREENING, session.id)
        completed = [e for e in events if e.action == AuditAction.SCREENING_COMPLETED]
        assert "risk_level" in completed[0].metadata


# ---------------------------------------------------------------------------
# Immutability: audit events cannot be mutated via the repository
# ---------------------------------------------------------------------------

class TestAuditImmutability:
    def test_repository_has_no_update_method(self, db_session: Session):
        repo = AuditRepository(db_session)
        assert not hasattr(repo, "update")

    def test_repository_has_no_delete_method(self, db_session: Session):
        repo = AuditRepository(db_session)
        assert not hasattr(repo, "delete")

    def test_audit_event_domain_object_is_frozen(self):
        from backend.audit.models import AuditActor, AuditEvent, AuditResource
        event = AuditEvent(
            action=AuditAction.PATIENT_CREATED,
            actor=AuditActor(actor_type=AuditActorType.SYSTEM, actor_id="svc"),
            resource=AuditResource(resource_type=AuditResourceType.PATIENT, resource_id="x"),
            outcome=AuditOutcome.SUCCESS,
        )
        with pytest.raises((AttributeError, TypeError)):
            event.action = AuditAction.PATIENT_DELETED  # type: ignore[misc]
