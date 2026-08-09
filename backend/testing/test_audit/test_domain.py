"""
Tests for audit domain objects: AuditEvent, AuditActor, AuditResource.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from backend.audit.enums import AuditAction, AuditActorType, AuditOutcome, AuditResourceType
from backend.audit.models import AuditActor, AuditEvent, AuditResource


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_event(**overrides) -> AuditEvent:
    defaults = dict(
        action=AuditAction.PATIENT_CREATED,
        actor=AuditActor(actor_type=AuditActorType.SYSTEM, actor_id="test-service"),
        resource=AuditResource(resource_type=AuditResourceType.PATIENT, resource_id="pat_001"),
        outcome=AuditOutcome.SUCCESS,
    )
    defaults.update(overrides)
    return AuditEvent(**defaults)


# ---------------------------------------------------------------------------
# AuditActor
# ---------------------------------------------------------------------------

class TestAuditActor:
    def test_stores_actor_type(self):
        actor = AuditActor(actor_type=AuditActorType.SYSTEM, actor_id="svc")
        assert actor.actor_type == AuditActorType.SYSTEM

    def test_stores_actor_id(self):
        actor = AuditActor(actor_type=AuditActorType.USER, actor_id="user-42")
        assert actor.actor_id == "user-42"

    def test_is_immutable(self):
        actor = AuditActor(actor_type=AuditActorType.SYSTEM, actor_id="svc")
        with pytest.raises((AttributeError, TypeError)):
            actor.actor_id = "changed"  # type: ignore[misc]

    def test_all_actor_types_constructable(self):
        for at in AuditActorType:
            actor = AuditActor(actor_type=at, actor_id="x")
            assert actor.actor_type == at


# ---------------------------------------------------------------------------
# AuditResource
# ---------------------------------------------------------------------------

class TestAuditResource:
    def test_stores_resource_type(self):
        resource = AuditResource(resource_type=AuditResourceType.SCREENING, resource_id="ses_1")
        assert resource.resource_type == AuditResourceType.SCREENING

    def test_stores_resource_id(self):
        resource = AuditResource(resource_type=AuditResourceType.PATIENT, resource_id="pat_99")
        assert resource.resource_id == "pat_99"

    def test_is_immutable(self):
        resource = AuditResource(resource_type=AuditResourceType.PATIENT, resource_id="x")
        with pytest.raises((AttributeError, TypeError)):
            resource.resource_id = "changed"  # type: ignore[misc]

    def test_all_resource_types_constructable(self):
        for rt in AuditResourceType:
            r = AuditResource(resource_type=rt, resource_id="x")
            assert r.resource_type == rt


# ---------------------------------------------------------------------------
# AuditEvent construction
# ---------------------------------------------------------------------------

class TestAuditEventConstruction:
    def test_auto_generates_id(self):
        event = make_event()
        assert event.id.startswith("aud_")

    def test_auto_generates_timestamp(self):
        event = make_event()
        assert isinstance(event.timestamp, datetime)
        assert event.timestamp.tzinfo is not None

    def test_stores_action(self):
        event = make_event(action=AuditAction.SCREENING_COMPLETED)
        assert event.action == AuditAction.SCREENING_COMPLETED

    def test_stores_actor(self):
        actor = AuditActor(actor_type=AuditActorType.USER, actor_id="u1")
        event = make_event(actor=actor)
        assert event.actor.actor_id == "u1"

    def test_stores_resource(self):
        resource = AuditResource(resource_type=AuditResourceType.SCREENING, resource_id="ses_1")
        event = make_event(resource=resource)
        assert event.resource.resource_id == "ses_1"

    def test_stores_outcome(self):
        event = make_event(outcome=AuditOutcome.FAILURE)
        assert event.outcome == AuditOutcome.FAILURE

    def test_default_outcome_is_success(self):
        event = make_event()
        assert event.outcome == AuditOutcome.SUCCESS

    def test_stores_correlation_id(self):
        event = make_event(correlation_id="corr-001")
        assert event.correlation_id == "corr-001"

    def test_default_correlation_id_is_none(self):
        event = make_event()
        assert event.correlation_id is None

    def test_stores_metadata(self):
        event = make_event(metadata={"risk_level": "HIGH"})
        assert event.metadata["risk_level"] == "HIGH"

    def test_default_metadata_is_empty_dict(self):
        event = make_event()
        assert event.metadata == {}

    def test_default_source(self):
        event = make_event()
        assert event.source == "anveksha"

    def test_custom_source(self):
        event = make_event(source="report-service")
        assert event.source == "report-service"

    def test_is_immutable(self):
        event = make_event()
        with pytest.raises((AttributeError, TypeError)):
            event.action = AuditAction.PATIENT_DELETED  # type: ignore[misc]

    def test_unique_ids(self):
        ids = {make_event().id for _ in range(50)}
        assert len(ids) == 50


# ---------------------------------------------------------------------------
# AuditEvent.to_dict
# ---------------------------------------------------------------------------

class TestAuditEventToDict:
    def test_returns_dict(self):
        assert isinstance(make_event().to_dict(), dict)

    def test_id_present(self):
        event = make_event()
        assert make_event().to_dict()["id"] is not None

    def test_action_is_string(self):
        d = make_event(action=AuditAction.PATIENT_CREATED).to_dict()
        assert d["action"] == "PATIENT_CREATED"

    def test_actor_type_is_string(self):
        d = make_event().to_dict()
        assert d["actor_type"] == "SYSTEM"

    def test_resource_type_is_string(self):
        d = make_event().to_dict()
        assert d["resource_type"] == "PATIENT"

    def test_outcome_is_string(self):
        d = make_event().to_dict()
        assert d["outcome"] == "SUCCESS"

    def test_timestamp_is_iso_string(self):
        d = make_event().to_dict()
        ts = d["timestamp"]
        assert isinstance(ts, str)
        datetime.fromisoformat(ts)  # must not raise

    def test_metadata_preserved(self):
        d = make_event(metadata={"k": "v"}).to_dict()
        assert d["metadata"]["k"] == "v"

    def test_correlation_id_none_when_not_set(self):
        d = make_event().to_dict()
        assert d["correlation_id"] is None

    def test_all_required_keys_present(self):
        d = make_event().to_dict()
        for key in ("id", "timestamp", "action", "actor_type", "actor_id",
                    "resource_type", "resource_id", "outcome",
                    "correlation_id", "metadata", "source"):
            assert key in d, f"Missing key: {key}"
