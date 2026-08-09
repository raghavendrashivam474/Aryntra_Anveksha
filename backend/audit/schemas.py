"""
backend/audit/schemas.py

Pydantic v2 response schemas for the audit API.

These schemas serialise AuditEvent domain objects for HTTP responses.
They are read-only — the audit API does not accept write payloads.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class AuditActorSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    actor_type: str
    actor_id:   str


class AuditResourceSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    resource_type: str
    resource_id:   str


class AuditEventSchema(BaseModel):
    """Full representation of one audit event returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id:             str
    timestamp:      datetime
    action:         str
    actor_type:     str
    actor_id:       str
    resource_type:  str
    resource_id:    str
    outcome:        str
    correlation_id: str | None
    metadata:       dict[str, Any]
    source:         str

    @classmethod
    def from_event(cls, event) -> "AuditEventSchema":
        """Build schema from an AuditEvent domain object."""
        d = event.to_dict()
        # timestamp is already an ISO string in to_dict; parse back for typed field
        if isinstance(d["timestamp"], str):
            d["timestamp"] = datetime.fromisoformat(d["timestamp"])
        return cls(**d)


class AuditEventListSchema(BaseModel):
    """Paginated list wrapper."""

    model_config = ConfigDict(from_attributes=True)

    total:  int
    events: list[AuditEventSchema]
