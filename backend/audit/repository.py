"""
backend/audit/repository.py

Persistence layer for audit events.

Responsibilities
----------------
- Translate AuditEvent domain objects to AuditEventModel rows.
- Translate AuditEventModel rows back to AuditEvent domain objects.
- Provide read operations filtered by resource, actor, correlation, action,
  outcome, and time range.

Immutability contract
---------------------
This repository intentionally exposes NO update() or delete() methods.
Audit records are append-only.  If that contract is ever broken, the
audit trail loses its legal and operational value.

JSON metadata
-------------
Python dicts are serialised to JSON strings for storage and
deserialised on read.  The column is nullable; None is stored when
no metadata was provided.
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from backend.audit.db_models import AuditEventModel
from backend.audit.enums import (
    AuditAction,
    AuditActorType,
    AuditOutcome,
    AuditResourceType,
)
from backend.audit.models import AuditActor, AuditEvent, AuditResource
from backend.core.exceptions import ResourceNotFoundError


class AuditRepository:
    """
    Read/write access to the audit_events table.

    Only record() mutates the database.  All other methods are reads.
    """

    def __init__(self, session: Session) -> None:
        self._session = session

    # ------------------------------------------------------------------
    # Write — append only
    # ------------------------------------------------------------------

    def record(self, event: AuditEvent) -> AuditEvent:
        """
        Persist an audit event.

        Returns the saved event (identical to input — ids are
        assigned by the domain layer before calling record()).
        """
        model = self._to_model(event)
        self._session.add(model)
        self._session.flush()
        return self._to_entity(model)

    # ------------------------------------------------------------------
    # Read — single event
    # ------------------------------------------------------------------

    def get_by_id(self, event_id: str) -> AuditEvent:
        """Return a single audit event or raise ResourceNotFoundError."""
        model = self._session.get(AuditEventModel, event_id)
        if model is None:
            raise ResourceNotFoundError(
                resource_type="audit_event", resource_id=event_id
            )
        return self._to_entity(model)

    # ------------------------------------------------------------------
    # Read — collections
    # ------------------------------------------------------------------

    def get_all(
        self,
        *,
        action:        AuditAction       | None = None,
        actor_type:    AuditActorType    | None = None,
        actor_id:      str               | None = None,
        resource_type: AuditResourceType | None = None,
        resource_id:   str               | None = None,
        outcome:       AuditOutcome      | None = None,
        correlation_id: str              | None = None,
        date_from:     datetime          | None = None,
        date_to:       datetime          | None = None,
    ) -> list[AuditEvent]:
        """
        Return audit events matching the supplied filters.

        All filters are optional and combinable.
        Results are ordered oldest-first (ascending timestamp).
        """
        q = self._session.query(AuditEventModel)

        if action        is not None: q = q.filter(AuditEventModel.action        == action.value)
        if actor_type    is not None: q = q.filter(AuditEventModel.actor_type    == actor_type.value)
        if actor_id      is not None: q = q.filter(AuditEventModel.actor_id      == actor_id)
        if resource_type is not None: q = q.filter(AuditEventModel.resource_type == resource_type.value)
        if resource_id   is not None: q = q.filter(AuditEventModel.resource_id   == resource_id)
        if outcome       is not None: q = q.filter(AuditEventModel.outcome       == outcome.value)
        if correlation_id is not None: q = q.filter(AuditEventModel.correlation_id == correlation_id)
        if date_from     is not None: q = q.filter(AuditEventModel.timestamp     >= date_from)
        if date_to       is not None: q = q.filter(AuditEventModel.timestamp     <= date_to)

        q = q.order_by(AuditEventModel.timestamp.asc())
        return [self._to_entity(m) for m in q.all()]

    def find_by_resource(
        self,
        resource_type: AuditResourceType,
        resource_id: str,
    ) -> list[AuditEvent]:
        """Return all events for a specific resource instance."""
        return self.get_all(resource_type=resource_type, resource_id=resource_id)

    def find_by_actor(
        self,
        actor_type: AuditActorType,
        actor_id: str,
    ) -> list[AuditEvent]:
        """Return all events performed by a specific actor."""
        return self.get_all(actor_type=actor_type, actor_id=actor_id)

    def find_by_correlation(self, correlation_id: str) -> list[AuditEvent]:
        """Return all events sharing a correlation ID."""
        return self.get_all(correlation_id=correlation_id)

    # ------------------------------------------------------------------
    # Mapping helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _to_model(event: AuditEvent) -> AuditEventModel:
        metadata_json = (
            json.dumps(event.metadata, default=str)
            if event.metadata
            else None
        )
        return AuditEventModel(
            id=event.id,
            timestamp=event.timestamp,
            action=event.action.value,
            actor_type=event.actor.actor_type.value,
            actor_id=event.actor.actor_id,
            resource_type=event.resource.resource_type.value,
            resource_id=event.resource.resource_id,
            outcome=event.outcome.value,
            correlation_id=event.correlation_id,
            metadata_json=metadata_json,
            source=event.source,
        )

    @staticmethod
    def _to_entity(model: AuditEventModel) -> AuditEvent:
        metadata: dict[str, Any] = {}
        if model.metadata_json:
            try:
                metadata = json.loads(model.metadata_json)
            except (json.JSONDecodeError, ValueError):
                metadata = {}

        return AuditEvent(
            id=model.id,
            timestamp=model.timestamp,
            action=AuditAction(model.action),
            actor=AuditActor(
                actor_type=AuditActorType(model.actor_type),
                actor_id=model.actor_id,
            ),
            resource=AuditResource(
                resource_type=AuditResourceType(model.resource_type),
                resource_id=model.resource_id,
            ),
            outcome=AuditOutcome(model.outcome),
            correlation_id=model.correlation_id,
            metadata=metadata,
            source=model.source,
        )
