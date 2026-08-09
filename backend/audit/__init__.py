"""
backend/audit

Audit and compliance layer for Aryntra Anveksha.

Public surface
--------------
    AuditService    — single interface for recording and querying events
    AuditRepository — persistence layer (inject into AuditService)
    AuditEvent      — immutable domain event object
    AuditAction     — controlled action vocabulary
    AuditActorType  — actor category vocabulary
    AuditResourceType — resource category vocabulary
    AuditOutcome    — outcome vocabulary
"""

from backend.audit.enums import AuditAction, AuditActorType, AuditOutcome, AuditResourceType
from backend.audit.models import AuditActor, AuditEvent, AuditResource
from backend.audit.repository import AuditRepository
from backend.audit.service import AuditService

__all__ = [
    "AuditAction",
    "AuditActorType",
    "AuditOutcome",
    "AuditResourceType",
    "AuditActor",
    "AuditEvent",
    "AuditResource",
    "AuditRepository",
    "AuditService",
]
