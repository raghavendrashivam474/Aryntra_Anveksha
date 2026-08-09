"""
Tests for AuditRepository — persistence and query behaviour.
"""

from __future__ import annotations

from datetime import datetime, timezone, timedelta

import pytest
from sqlalchemy.orm import Session

from backend.audit.enums import AuditAction, AuditActorType, AuditOutcome, AuditResourceType
from backend.audit.models import AuditActor, AuditEvent, AuditResource
from backend.audit.repository import AuditRepository
from backend.core.exceptions import ResourceNotFoundError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_event(
    action=AuditAction.PATIENT_CREATED,
    actor_type=AuditActorType.SYSTEM,
    actor_id="svc",
    resource_type=AuditResourceType.PATIENT,
    resource_id="pat_001",
    outcome=AuditOutcome.SUCCESS,
    correlation_id=None,
    metadata=None,
) -> AuditEvent:
    return AuditEvent(
        action=action,
        actor=AuditActor(actor_type=actor_type, actor_id=actor_id),
        resource=AuditResource(resource_type=resource_type, resource_id=resource_id),
        outcome=outcome,
        correlation_id=correlation_id,
        metadata=metadata or {},
    )


# ---------------------------------------------------------------------------
# record()
# ---------------------------------------------------------------------------

class TestAuditRepositoryRecord:
    def test_record_returns_audit_event(self, db_session: Session):
        repo  = AuditRepository(db_session)
        event = make_event()
        saved = repo.record(event)
        assert isinstance(saved, AuditEvent)

    def test_record_preserves_id(self, db_session: Session):
        repo  = AuditRepository(db_session)
        event = make_event()
        saved = repo.record(event)
        assert saved.id == event.id

    def test_record_preserves_action(self, db_session: Session):
        repo  = AuditRepository(db_session)
        saved = repo.record(make_event(action=AuditAction.SCREENING_COMPLETED))
        assert saved.action == AuditAction.SCREENING_COMPLETED

    def test_record_preserves_actor(self, db_session: Session):
        repo  = AuditRepository(db_session)
        saved = repo.record(make_event(actor_id="user-99"))
        assert saved.actor.actor_id == "user-99"

    def test_record_preserves_resource(self, db_session: Session):
        repo  = AuditRepository(db_session)
        saved = repo.record(make_event(resource_id="ses_123"))
        assert saved.resource.resource_id == "ses_123"

    def test_record_preserves_outcome(self, db_session: Session):
        repo  = AuditRepository(db_session)
        saved = repo.record(make_event(outcome=AuditOutcome.FAILURE))
        assert saved.outcome == AuditOutcome.FAILURE

    def test_record_preserves_correlation_id(self, db_session: Session):
        repo  = AuditRepository(db_session)
        saved = repo.record(make_event(correlation_id="corr-abc"))
        assert saved.correlation_id == "corr-abc"

    def test_record_preserves_metadata(self, db_session: Session):
        repo  = AuditRepository(db_session)
        saved = repo.record(make_event(metadata={"risk": "HIGH"}))
        assert saved.metadata["risk"] == "HIGH"

    def test_record_multiple_events(self, db_session: Session):
        repo = AuditRepository(db_session)
        for i in range(5):
            repo.record(make_event(resource_id=f"pat_{i}"))
        assert len(repo.get_all()) == 5

    def test_no_update_method(self, db_session: Session):
        repo = AuditRepository(db_session)
        assert not hasattr(repo, "update")

    def test_no_delete_method(self, db_session: Session):
        repo = AuditRepository(db_session)
        assert not hasattr(repo, "delete")


# ---------------------------------------------------------------------------
# get_by_id()
# ---------------------------------------------------------------------------

class TestAuditRepositoryGetById:
    def test_returns_correct_event(self, db_session: Session):
        repo  = AuditRepository(db_session)
        event = make_event()
        repo.record(event)
        retrieved = repo.get_by_id(event.id)
        assert retrieved.id == event.id

    def test_raises_for_unknown_id(self, db_session: Session):
        repo = AuditRepository(db_session)
        with pytest.raises(ResourceNotFoundError):
            repo.get_by_id("does_not_exist")

    def test_returns_audit_event_type(self, db_session: Session):
        repo  = AuditRepository(db_session)
        event = make_event()
        repo.record(event)
        assert isinstance(repo.get_by_id(event.id), AuditEvent)


# ---------------------------------------------------------------------------
# get_all() — unfiltered
# ---------------------------------------------------------------------------

class TestAuditRepositoryGetAll:
    def test_empty_returns_empty_list(self, db_session: Session):
        assert AuditRepository(db_session).get_all() == []

    def test_returns_all_recorded_events(self, db_session: Session):
        repo = AuditRepository(db_session)
        for i in range(3):
            repo.record(make_event(resource_id=f"pat_{i}"))
        assert len(repo.get_all()) == 3

    def test_ordered_by_timestamp_ascending(self, db_session: Session):
        repo = AuditRepository(db_session)
        for i in range(4):
            repo.record(make_event(resource_id=f"r{i}"))
        events = repo.get_all()
        timestamps = [e.timestamp for e in events]
        assert timestamps == sorted(timestamps)


# ---------------------------------------------------------------------------
# get_all() — filters
# ---------------------------------------------------------------------------

class TestAuditRepositoryFilters:
    def test_filter_by_action(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event(action=AuditAction.PATIENT_CREATED))
        repo.record(make_event(action=AuditAction.SCREENING_COMPLETED, resource_id="ses_1"))
        results = repo.get_all(action=AuditAction.PATIENT_CREATED)
        assert len(results) == 1
        assert results[0].action == AuditAction.PATIENT_CREATED

    def test_filter_by_resource_type(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event(resource_type=AuditResourceType.PATIENT, resource_id="p1"))
        repo.record(make_event(resource_type=AuditResourceType.SCREENING, resource_id="s1"))
        results = repo.get_all(resource_type=AuditResourceType.SCREENING)
        assert len(results) == 1
        assert results[0].resource.resource_type == AuditResourceType.SCREENING

    def test_filter_by_resource_id(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event(resource_id="pat_001"))
        repo.record(make_event(resource_id="pat_002"))
        results = repo.get_all(resource_id="pat_001")
        assert len(results) == 1

    def test_filter_by_actor_type(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event(actor_type=AuditActorType.SYSTEM))
        repo.record(make_event(actor_type=AuditActorType.AI_PROVIDER, resource_id="x"))
        results = repo.get_all(actor_type=AuditActorType.AI_PROVIDER)
        assert len(results) == 1

    def test_filter_by_actor_id(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event(actor_id="svc-a"))
        repo.record(make_event(actor_id="svc-b", resource_id="r2"))
        results = repo.get_all(actor_id="svc-a")
        assert len(results) == 1

    def test_filter_by_outcome(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event(outcome=AuditOutcome.SUCCESS))
        repo.record(make_event(outcome=AuditOutcome.FAILURE, resource_id="r2"))
        results = repo.get_all(outcome=AuditOutcome.FAILURE)
        assert len(results) == 1
        assert results[0].outcome == AuditOutcome.FAILURE

    def test_filter_by_correlation_id(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event(correlation_id="c-001"))
        repo.record(make_event(correlation_id="c-001", resource_id="r2"))
        repo.record(make_event(correlation_id="c-002", resource_id="r3"))
        results = repo.get_all(correlation_id="c-001")
        assert len(results) == 2

    def test_combined_filters(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event(
            action=AuditAction.PATIENT_CREATED,
            resource_type=AuditResourceType.PATIENT,
            resource_id="pat_match",
        ))
        repo.record(make_event(
            action=AuditAction.SCREENING_COMPLETED,
            resource_type=AuditResourceType.SCREENING,
            resource_id="ses_other",
        ))
        results = repo.get_all(
            action=AuditAction.PATIENT_CREATED,
            resource_type=AuditResourceType.PATIENT,
        )
        assert len(results) == 1
        assert results[0].resource.resource_id == "pat_match"

    def test_filter_no_match_returns_empty(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event())
        results = repo.get_all(resource_id="does_not_exist")
        assert results == []


# ---------------------------------------------------------------------------
# find_by_resource()
# ---------------------------------------------------------------------------

class TestAuditRepositoryFindByResource:
    def test_returns_matching_events(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event(resource_type=AuditResourceType.PATIENT, resource_id="pat_A"))
        repo.record(make_event(resource_type=AuditResourceType.PATIENT, resource_id="pat_A",
                               action=AuditAction.PATIENT_VIEWED))
        repo.record(make_event(resource_type=AuditResourceType.PATIENT, resource_id="pat_B"))
        results = repo.find_by_resource(AuditResourceType.PATIENT, "pat_A")
        assert len(results) == 2

    def test_returns_empty_for_unknown_resource(self, db_session: Session):
        repo = AuditRepository(db_session)
        results = repo.find_by_resource(AuditResourceType.SCREENING, "unknown")
        assert results == []


# ---------------------------------------------------------------------------
# find_by_actor()
# ---------------------------------------------------------------------------

class TestAuditRepositoryFindByActor:
    def test_returns_matching_events(self, db_session: Session):
        repo = AuditRepository(db_session)
        repo.record(make_event(actor_type=AuditActorType.SYSTEM, actor_id="svc-x"))
        repo.record(make_event(actor_type=AuditActorType.SYSTEM, actor_id="svc-x",
                               resource_id="r2"))
        repo.record(make_event(actor_type=AuditActorType.SYSTEM, actor_id="svc-y",
                               resource_id="r3"))
        results = repo.find_by_actor(AuditActorType.SYSTEM, "svc-x")
        assert len(results) == 2

    def test_returns_empty_for_unknown_actor(self, db_session: Session):
        repo = AuditRepository(db_session)
        assert repo.find_by_actor(AuditActorType.USER, "ghost") == []


# ---------------------------------------------------------------------------
# find_by_correlation()
# ---------------------------------------------------------------------------

class TestAuditRepositoryFindByCorrelation:
    def test_returns_all_events_with_correlation(self, db_session: Session):
        repo = AuditRepository(db_session)
        for action in (AuditAction.SCREENING_CREATED,
                       AuditAction.SCREENING_COMPLETED,
                       AuditAction.ASSESSMENT_GENERATED):
            repo.record(make_event(action=action, correlation_id="wf-001",
                                   resource_id="ses_1"))
        results = repo.find_by_correlation("wf-001")
        assert len(results) == 3

    def test_returns_empty_for_unknown_correlation(self, db_session: Session):
        repo = AuditRepository(db_session)
        assert repo.find_by_correlation("no-such-corr") == []
