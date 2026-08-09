"""
backend/audit/models.py

Pure-Python domain representation of an audit event.

This is the audit layer equivalent of domain entities such as
Patient and RiskAssessment.  It is a plain dataclass — no SQLAlchemy,
no Pydantic, no framework dependencies.

Immutability contract
---------------------
AuditEvent instances are treated as immutable value objects once
created.  The audit system is append-only: existing events are never
modified or deleted.  If a correction is required, a new event is
recorded that references the original.

Sensitive data
--------------
The metadata dict must never contain passwords, API keys, tokens,
authentication secrets, or unnecessary copies of patient medical
details.  Use references (patient_id, screening_id) and safe
operational metadata (risk_level, provider name, format).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from backend.audit.enums import AuditAction, AuditActorType, AuditOutcome, AuditResourceType


def _utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


def _new_id() -> str:
    return f"aud_{uuid4().hex}"


@dataclass(frozen=True)
class AuditActor:
    """
    Identifies who performed an action.

    actor_type : Category of actor (USER, SYSTEM, AI_PROVIDER …).
    actor_id   : Identifier within that category (user-123, openai …).
    """

    actor_type: AuditActorType
    actor_id: str


@dataclass(frozen=True)
class AuditResource:
    """
    Identifies what was acted upon.

    resource_type : Category of resource (PATIENT, SCREENING …).
    resource_id   : Identifier of the specific resource instance.
    """

    resource_type: AuditResourceType
    resource_id: str


@dataclass(frozen=True)
class AuditEvent:
    """
    Immutable record of a single auditable action.

    Fields
    ------
    id             : Unique audit event identifier (aud_<uuid>).
    timestamp      : UTC datetime the event was recorded.
    action         : What happened (AuditAction enum value).
    actor          : Who caused the action.
    resource       : What was acted upon.
    outcome        : Whether the action succeeded.
    correlation_id : Optional token linking related events in one workflow.
    metadata       : Safe key/value pairs providing operational context.
                     Must not contain secrets or full sensitive records.
    source         : Name of the component that recorded the event.
    """

    action:         AuditAction
    actor:          AuditActor
    resource:       AuditResource
    outcome:        AuditOutcome
    id:             str                  = field(default_factory=_new_id)
    timestamp:      datetime             = field(default_factory=_utc_now)
    correlation_id: str | None           = None
    metadata:       dict[str, Any]       = field(default_factory=dict)
    source:         str                  = "anveksha"

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary for storage and API responses."""
        return {
            "id":             self.id,
            "timestamp":      self.timestamp.isoformat(),
            "action":         self.action.value,
            "actor_type":     self.actor.actor_type.value,
            "actor_id":       self.actor.actor_id,
            "resource_type":  self.resource.resource_type.value,
            "resource_id":    self.resource.resource_id,
            "outcome":        self.outcome.value,
            "correlation_id": self.correlation_id,
            "metadata":       self.metadata,
            "source":         self.source,
        }
