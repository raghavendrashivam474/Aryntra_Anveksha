"""
backend/audit/service.py

Central audit service — the single interface for recording audit events.

Every component in Anveksha that needs to record an auditable action
calls AuditService.record().  No component writes to the audit
repository directly.

Design
------
- AuditService accepts an AuditRepository (injected, never constructed
  internally) so it can be used in tests without a real database.
- record() is intentionally non-raising: if audit persistence fails
  the application LOGS the error but does NOT propagate it.
  The primary workflow must not fail because audit recording failed.
- All enum validation happens before the repository is called so that
  invalid vocabulary is caught at the service boundary.

Sensitive data
--------------
The service does not inspect or filter metadata contents.
Callers are responsible for ensuring metadata is safe.
See AUDIT_ARCHITECTURE.md for the full policy.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from backend.audit.enums import AuditAction, AuditActorType, AuditOutcome, AuditResourceType
from backend.audit.models import AuditActor, AuditEvent, AuditResource
from backend.audit.repository import AuditRepository

logger = logging.getLogger(__name__)


class AuditService:
    """
    Records audit events on behalf of the application.

    Usage
    -----
        audit = AuditService(AuditRepository(db_session))
        audit.record(
            action=AuditAction.PATIENT_CREATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id="screening-service",
            resource_type=AuditResourceType.PATIENT,
            resource_id=patient.id,
            outcome=AuditOutcome.SUCCESS,
        )
    """

    def __init__(self, repository: AuditRepository) -> None:
        self._repository = repository

    def record(
        self,
        *,
        action:         AuditAction,
        actor_type:     AuditActorType,
        actor_id:       str,
        resource_type:  AuditResourceType,
        resource_id:    str,
        outcome:        AuditOutcome       = AuditOutcome.SUCCESS,
        correlation_id: str | None         = None,
        metadata:       dict[str, Any]     | None = None,
        source:         str                = "anveksha",
    ) -> AuditEvent | None:
        """
        Build and persist one audit event.

        Returns the persisted AuditEvent on success, or None if
        persistence failed (error is logged, not raised).
        """
        event = AuditEvent(
            action=action,
            actor=AuditActor(actor_type=actor_type, actor_id=actor_id),
            resource=AuditResource(resource_type=resource_type, resource_id=resource_id),
            outcome=outcome,
            correlation_id=correlation_id,
            metadata=metadata or {},
            source=source,
        )
        try:
            saved = self._repository.record(event)
            logger.debug(
                "Audit recorded: %s on %s/%s by %s/%s [%s]",
                event.action.value,
                event.resource.resource_type.value,
                event.resource.resource_id,
                event.actor.actor_type.value,
                event.actor.actor_id,
                event.outcome.value,
            )
            return saved
        except Exception as exc:  # pragma: no cover
            logger.error(
                "Audit persistence failed for action=%s resource=%s/%s: %s",
                event.action.value,
                event.resource.resource_type.value,
                event.resource.resource_id,
                exc,
            )
            return None

    # ------------------------------------------------------------------
    # Query delegation — thin pass-through so callers only need one object
    # ------------------------------------------------------------------

    def get_by_id(self, event_id: str) -> AuditEvent:
        return self._repository.get_by_id(event_id)

    def get_all(self, **filters) -> list[AuditEvent]:
        return self._repository.get_all(**filters)

    def find_by_resource(
        self,
        resource_type: AuditResourceType,
        resource_id: str,
    ) -> list[AuditEvent]:
        return self._repository.find_by_resource(resource_type, resource_id)

    def find_by_actor(
        self,
        actor_type: AuditActorType,
        actor_id: str,
    ) -> list[AuditEvent]:
        return self._repository.find_by_actor(actor_type, actor_id)

    def find_by_correlation(self, correlation_id: str) -> list[AuditEvent]:
        return self._repository.find_by_correlation(correlation_id)
