"""
Tests for the audit REST API.

Uses the shared test_client fixture (FastAPI TestClient with in-memory DB).
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.audit.enums import AuditAction, AuditActorType, AuditOutcome, AuditResourceType
from backend.audit.repository import AuditRepository
from backend.audit.service import AuditService


def seed_event(
    db_session,
    action=AuditAction.PATIENT_CREATED,
    actor_type=AuditActorType.SYSTEM,
    actor_id="svc",
    resource_type=AuditResourceType.PATIENT,
    resource_id="pat_001",
    outcome=AuditOutcome.SUCCESS,
    correlation_id=None,
    metadata=None,
):
    svc = AuditService(AuditRepository(db_session))
    return svc.record(
        action=action,
        actor_type=actor_type,
        actor_id=actor_id,
        resource_type=resource_type,
        resource_id=resource_id,
        outcome=outcome,
        correlation_id=correlation_id,
        metadata=metadata or {},
    )


# ---------------------------------------------------------------------------
# GET /audit/events
# ---------------------------------------------------------------------------

class TestListAuditEvents:
    def test_returns_200(self, test_client: TestClient):
        resp = test_client.get("/audit/events")
        assert resp.status_code == 200

    def test_returns_empty_list_initially(self, test_client: TestClient):
        resp = test_client.get("/audit/events")
        body = resp.json()
        assert body["total"] == 0
        assert body["events"] == []

    def test_returns_recorded_events(
        self, test_client: TestClient, db_session
    ):
        seed_event(db_session)
        resp = test_client.get("/audit/events")
        body = resp.json()
        assert body["total"] == 1
        assert len(body["events"]) == 1

    def test_event_has_required_fields(
        self, test_client: TestClient, db_session
    ):
        seed_event(db_session)
        event = test_client.get("/audit/events").json()["events"][0]
        for field in ("id", "timestamp", "action", "actor_type", "actor_id",
                      "resource_type", "resource_id", "outcome",
                      "correlation_id", "metadata", "source"):
            assert field in event, f"Missing field: {field}"

    def test_filter_by_action(self, test_client: TestClient, db_session):
        seed_event(db_session, action=AuditAction.PATIENT_CREATED)
        seed_event(db_session, action=AuditAction.SCREENING_COMPLETED,
                   resource_type=AuditResourceType.SCREENING, resource_id="ses_1")
        resp = test_client.get("/audit/events?action=PATIENT_CREATED")
        body = resp.json()
        assert body["total"] == 1
        assert body["events"][0]["action"] == "PATIENT_CREATED"

    def test_filter_by_resource_type(self, test_client: TestClient, db_session):
        seed_event(db_session, resource_type=AuditResourceType.PATIENT, resource_id="p1")
        seed_event(db_session, resource_type=AuditResourceType.SCREENING, resource_id="s1")
        resp = test_client.get("/audit/events?resource_type=SCREENING")
        body = resp.json()
        assert body["total"] == 1

    def test_filter_by_resource_id(self, test_client: TestClient, db_session):
        seed_event(db_session, resource_id="pat_target")
        seed_event(db_session, resource_id="pat_other")
        resp = test_client.get("/audit/events?resource_id=pat_target")
        body = resp.json()
        assert body["total"] == 1

    def test_filter_by_outcome(self, test_client: TestClient, db_session):
        seed_event(db_session, outcome=AuditOutcome.SUCCESS)
        seed_event(db_session, outcome=AuditOutcome.FAILURE, resource_id="r2")
        resp = test_client.get("/audit/events?outcome=FAILURE")
        body = resp.json()
        assert body["total"] == 1

    def test_filter_by_correlation_id(self, test_client: TestClient, db_session):
        seed_event(db_session, correlation_id="corr-x")
        seed_event(db_session, correlation_id="corr-x", resource_id="r2")
        seed_event(db_session, correlation_id="corr-y", resource_id="r3")
        resp = test_client.get("/audit/events?correlation_id=corr-x")
        body = resp.json()
        assert body["total"] == 2

    def test_filter_no_match_returns_empty(self, test_client: TestClient, db_session):
        seed_event(db_session)
        resp = test_client.get("/audit/events?resource_id=nonexistent")
        body = resp.json()
        assert body["total"] == 0


# ---------------------------------------------------------------------------
# GET /audit/events/{event_id}
# ---------------------------------------------------------------------------

class TestGetAuditEvent:
    def test_returns_200_for_existing_event(
        self, test_client: TestClient, db_session
    ):
        event = seed_event(db_session)
        resp = test_client.get(f"/audit/events/{event.id}")
        assert resp.status_code == 200

    def test_returns_correct_event(
        self, test_client: TestClient, db_session
    ):
        event = seed_event(db_session, resource_id="pat_specific")
        resp = test_client.get(f"/audit/events/{event.id}")
        body = resp.json()
        assert body["id"] == event.id
        assert body["resource_id"] == "pat_specific"

    def test_returns_404_for_unknown_id(self, test_client: TestClient):
        resp = test_client.get("/audit/events/aud_does_not_exist")
        assert resp.status_code == 404

    def test_404_detail_message(self, test_client: TestClient):
        resp = test_client.get("/audit/events/aud_ghost")
        assert "not found" in resp.json()["detail"].lower()


# ---------------------------------------------------------------------------
# GET /audit/resources/{resource_type}/{resource_id}
# ---------------------------------------------------------------------------

class TestGetResourceTimeline:
    def test_returns_200(self, test_client: TestClient, db_session):
        seed_event(db_session, resource_type=AuditResourceType.SCREENING,
                   resource_id="ses_timeline")
        resp = test_client.get("/audit/resources/SCREENING/ses_timeline")
        assert resp.status_code == 200

    def test_returns_events_for_resource(
        self, test_client: TestClient, db_session
    ):
        seed_event(db_session, resource_type=AuditResourceType.SCREENING,
                   resource_id="ses_X")
        seed_event(db_session, resource_type=AuditResourceType.SCREENING,
                   resource_id="ses_X", action=AuditAction.SCREENING_COMPLETED)
        seed_event(db_session, resource_type=AuditResourceType.SCREENING,
                   resource_id="ses_Y")
        resp = test_client.get("/audit/resources/SCREENING/ses_X")
        body = resp.json()
        assert body["total"] == 2

    def test_returns_empty_for_unknown_resource(self, test_client: TestClient):
        resp = test_client.get("/audit/resources/PATIENT/unknown_pat")
        body = resp.json()
        assert body["total"] == 0
        assert body["events"] == []

    def test_invalid_resource_type_returns_422(self, test_client: TestClient):
        resp = test_client.get("/audit/resources/MEDICATION/x")
        assert resp.status_code == 422

    def test_timeline_ordered_by_timestamp(
        self, test_client: TestClient, db_session
    ):
        for action in (AuditAction.SCREENING_CREATED,
                       AuditAction.RESPONSE_SUBMITTED,
                       AuditAction.SCREENING_COMPLETED):
            seed_event(db_session, action=action,
                       resource_type=AuditResourceType.SCREENING,
                       resource_id="ses_order")
        resp = test_client.get("/audit/resources/SCREENING/ses_order")
        events = resp.json()["events"]
        timestamps = [e["timestamp"] for e in events]
        assert timestamps == sorted(timestamps)
