"""
Tests for AuditService — the central audit recording interface.
"""

from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from backend.audit.enums import AuditAction, AuditActorType, AuditOutcome, AuditResourceType
from backend.audit.models import AuditEvent
from backend.audit.repository import AuditRepository
from backend.audit.service import AuditService
from backend.core.exceptions import ResourceNotFoundError


def make_service(db_session: Session) -> AuditService:
    return AuditService(AuditRepository(db_session))


class TestAuditServiceRecord:
    def test_record_returns_audit_event(self, db_session: Session):
        svc = make_service(db_session)
        result = svc.record(
            action=AuditAction.PATIENT_CREATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="svc",
            resource_type=AuditResourceType.PATIENT,
            resource_id="pat_001",
            outcome=AuditOutcome.SUCCESS,
        )
        assert isinstance(result, AuditEvent)

    def test_record_persists_event(self, db_session: Session):
        svc = make_service(db_session)
        svc.record(
            action=AuditAction.SCREENING_COMPLETED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="svc",
            resource_type=AuditResourceType.SCREENING,
            resource_id="ses_001",
            outcome=AuditOutcome.SUCCESS,
        )
        events = svc.get_all()
        assert len(events) == 1

    def test_record_with_metadata(self, db_session: Session):
        svc = make_service(db_session)
        svc.record(
            action=AuditAction.ASSESSMENT_GENERATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="svc",
            resource_type=AuditResourceType.ASSESSMENT,
            resource_id="asmnt_001",
            outcome=AuditOutcome.SUCCESS,
            metadata={"risk_level": "HIGH", "score": 75.0},
        )
        events = svc.get_all()
        assert events[0].metadata["risk_level"] == "HIGH"

    def test_record_with_correlation_id(self, db_session: Session):
        svc = make_service(db_session)
        svc.record(
            action=AuditAction.SCREENING_COMPLETED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="svc",
            resource_type=AuditResourceType.SCREENING,
            resource_id="ses_001",
            outcome=AuditOutcome.SUCCESS,
            correlation_id="ses_001",
        )
        events = svc.find_by_correlation("ses_001")
        assert len(events) == 1

    def test_record_defaults_outcome_to_success(self, db_session: Session):
        svc = make_service(db_session)
        result = svc.record(
            action=AuditAction.PATIENT_CREATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="svc",
            resource_type=AuditResourceType.PATIENT,
            resource_id="pat_x",
        )
        assert result.outcome == AuditOutcome.SUCCESS

    def test_record_ai_provider_actor(self, db_session: Session):
        svc = make_service(db_session)
        result = svc.record(
            action=AuditAction.AI_ASSESSMENT_GENERATED,
            actor_type=AuditActorType.AI_PROVIDER,
            actor_id="openai",
            resource_type=AuditResourceType.SCREENING,
            resource_id="ses_001",
            outcome=AuditOutcome.SUCCESS,
            metadata={"provider": "openai", "model": "gpt-4", "confidence": 0.92},
        )
        assert result.actor.actor_id == "openai"
        assert result.metadata["confidence"] == 0.92

    def test_record_ai_failure(self, db_session: Session):
        svc = make_service(db_session)
        result = svc.record(
            action=AuditAction.AI_ASSESSMENT_FAILED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="svc",
            resource_type=AuditResourceType.SCREENING,
            resource_id="ses_001",
            outcome=AuditOutcome.PARTIAL,
            metadata={"fallback_used": True},
        )
        assert result.outcome == AuditOutcome.PARTIAL
        assert result.metadata["fallback_used"] is True


class TestAuditServiceGetById:
    def test_get_by_id_returns_event(self, db_session: Session):
        svc = make_service(db_session)
        recorded = svc.record(
            action=AuditAction.PATIENT_CREATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="svc",
            resource_type=AuditResourceType.PATIENT,
            resource_id="pat_x",
        )
        fetched = svc.get_by_id(recorded.id)
        assert fetched.id == recorded.id

    def test_get_by_id_raises_for_unknown(self, db_session: Session):
        svc = make_service(db_session)
        with pytest.raises(ResourceNotFoundError):
            svc.get_by_id("aud_does_not_exist")


class TestAuditServiceGetAll:
    def test_empty_initially(self, db_session: Session):
        svc = make_service(db_session)
        assert svc.get_all() == []

    def test_returns_recorded_events(self, db_session: Session):
        svc = make_service(db_session)
        for i in range(3):
            svc.record(
                action=AuditAction.PATIENT_CREATED,
                actor_type=AuditActorType.SYSTEM,
                actor_id="svc",
                resource_type=AuditResourceType.PATIENT,
                resource_id=f"pat_{i}",
            )
        assert len(svc.get_all()) == 3


class TestAuditServiceFindByResource:
    def test_returns_events_for_resource(self, db_session: Session):
        svc = make_service(db_session)
        svc.record(
            action=AuditAction.SCREENING_CREATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="svc",
            resource_type=AuditResourceType.SCREENING,
            resource_id="ses_target",
        )
        svc.record(
            action=AuditAction.SCREENING_COMPLETED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="svc",
            resource_type=AuditResourceType.SCREENING,
            resource_id="ses_target",
        )
        svc.record(
            action=AuditAction.SCREENING_CREATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="svc",
            resource_type=AuditResourceType.SCREENING,
            resource_id="ses_other",
        )
        results = svc.find_by_resource(AuditResourceType.SCREENING, "ses_target")
        assert len(results) == 2


class TestAuditServiceFindByActor:
    def test_returns_events_for_actor(self, db_session: Session):
        svc = make_service(db_session)
        svc.record(
            action=AuditAction.AI_ASSESSMENT_GENERATED,
            actor_type=AuditActorType.AI_PROVIDER,
            actor_id="openai",
            resource_type=AuditResourceType.SCREENING,
            resource_id="ses_1",
        )
        svc.record(
            action=AuditAction.PATIENT_CREATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="screening-service",
            resource_type=AuditResourceType.PATIENT,
            resource_id="pat_1",
        )
        results = svc.find_by_actor(AuditActorType.AI_PROVIDER, "openai")
        assert len(results) == 1
        assert results[0].actor.actor_id == "openai"


class TestAuditServiceFindByCorrelation:
    def test_groups_related_events(self, db_session: Session):
        svc = make_service(db_session)
        for action in (
            AuditAction.SCREENING_CREATED,
            AuditAction.SCREENING_COMPLETED,
            AuditAction.ASSESSMENT_GENERATED,
            AuditAction.AI_ASSESSMENT_GENERATED,
        ):
            svc.record(
                action=action,
                actor_type=AuditActorType.SYSTEM,
                actor_id="svc",
                resource_type=AuditResourceType.SCREENING,
                resource_id="ses_wf",
                correlation_id="ses_wf",
            )
        results = svc.find_by_correlation("ses_wf")
        assert len(results) == 4
