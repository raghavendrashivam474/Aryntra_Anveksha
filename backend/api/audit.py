"""
backend/api/audit.py

Read-only audit REST API.

Endpoints
---------
GET /audit/events
    List audit events with optional filters.

GET /audit/events/{event_id}
    Retrieve a single audit event by ID.

GET /audit/resources/{resource_type}/{resource_id}
    Retrieve all events for a specific resource.

Filters supported on GET /audit/events
---------------------------------------
    actor_id, actor_type, action, resource_type, resource_id,
    outcome, correlation_id, date_from, date_to

The audit API is intentionally read-only.
No POST / PUT / DELETE endpoints exist here.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.audit.enums import (
    AuditAction,
    AuditActorType,
    AuditOutcome,
    AuditResourceType,
)
from backend.audit.repository import AuditRepository
from backend.audit.schemas import AuditEventListSchema, AuditEventSchema
from backend.audit.service import AuditService
from backend.core.exceptions import ResourceNotFoundError
from backend.database.session import get_db

router = APIRouter(prefix="/audit", tags=["audit"])


# ---------------------------------------------------------------------------
# Dependency
# ---------------------------------------------------------------------------

def _get_audit_service(db: Session = Depends(get_db)) -> AuditService:
    return AuditService(AuditRepository(db))


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get(
    "/events",
    response_model=AuditEventListSchema,
    summary="List audit events",
)
def list_events(
    actor_id:       Optional[str]           = Query(default=None),
    actor_type:     Optional[AuditActorType]    = Query(default=None),
    action:         Optional[AuditAction]        = Query(default=None),
    resource_type:  Optional[AuditResourceType]  = Query(default=None),
    resource_id:    Optional[str]           = Query(default=None),
    outcome:        Optional[AuditOutcome]       = Query(default=None),
    correlation_id: Optional[str]           = Query(default=None),
    date_from:      Optional[datetime]      = Query(default=None),
    date_to:        Optional[datetime]      = Query(default=None),
    audit: AuditService = Depends(_get_audit_service),
):
    events = audit.get_all(
        actor_id=actor_id,
        actor_type=actor_type,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        outcome=outcome,
        correlation_id=correlation_id,
        date_from=date_from,
        date_to=date_to,
    )
    return AuditEventListSchema(
        total=len(events),
        events=[AuditEventSchema.from_event(e) for e in events],
    )


@router.get(
    "/events/{event_id}",
    response_model=AuditEventSchema,
    summary="Get a single audit event",
)
def get_event(
    event_id: str,
    audit: AuditService = Depends(_get_audit_service),
):
    try:
        event = audit.get_by_id(event_id)
    except ResourceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audit event '{event_id}' not found.",
        )
    return AuditEventSchema.from_event(event)


@router.get(
    "/resources/{resource_type}/{resource_id}",
    response_model=AuditEventListSchema,
    summary="Get audit timeline for a resource",
)
def get_resource_timeline(
    resource_type: AuditResourceType,
    resource_id: str,
    audit: AuditService = Depends(_get_audit_service),
):
    try:
        rt = AuditResourceType(resource_type)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unknown resource type: {resource_type!r}",
        )
    events = audit.find_by_resource(rt, resource_id)
    return AuditEventListSchema(
        total=len(events),
        events=[AuditEventSchema.from_event(e) for e in events],
    )
