"""
backend/audit/db_models.py

SQLAlchemy ORM model for audit event persistence.

Naming convention
-----------------
The table is named audit_events.  The ORM class is AuditEventModel
to distinguish it from the domain dataclass AuditEvent in models.py.

Immutability enforcement
------------------------
The application layer never issues UPDATE or DELETE against this table.
The repository exposes only record() and read operations.
Enforcement at the database level (triggers, permissions) is a
deployment concern for M10; the application enforces it by design.

Column choices
--------------
All enum values are stored as VARCHAR so the table remains readable
without joining to lookup tables.  The metadata JSON column holds
safe operational context — never secrets or full patient records.
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.base import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


class AuditEventModel(Base):
    """Persistent representation of one audit event."""

    __tablename__ = "audit_events"

    id:             Mapped[str]        = mapped_column(String(64),   primary_key=True)
    timestamp:      Mapped[datetime]   = mapped_column(DateTime(timezone=True), default=_now, nullable=False)
    action:         Mapped[str]        = mapped_column(String(64),   nullable=False)
    actor_type:     Mapped[str]        = mapped_column(String(32),   nullable=False)
    actor_id:       Mapped[str]        = mapped_column(String(128),  nullable=False)
    resource_type:  Mapped[str]        = mapped_column(String(32),   nullable=False)
    resource_id:    Mapped[str]        = mapped_column(String(128),  nullable=False)
    outcome:        Mapped[str]        = mapped_column(String(16),   nullable=False)
    correlation_id: Mapped[str | None] = mapped_column(String(128),  nullable=True)
    metadata_json:  Mapped[str | None] = mapped_column(Text,         nullable=True)
    source:         Mapped[str]        = mapped_column(String(64),   nullable=False, default="anveksha")

    # Indexes supporting the most common query patterns
    __table_args__ = (
        Index("ix_audit_resource",    "resource_type", "resource_id"),
        Index("ix_audit_actor",       "actor_type",    "actor_id"),
        Index("ix_audit_action",      "action"),
        Index("ix_audit_correlation", "correlation_id"),
        Index("ix_audit_timestamp",   "timestamp"),
    )

    def __repr__(self) -> str:
        return (
            f"<AuditEventModel id={self.id!r} "
            f"action={self.action!r} "
            f"resource={self.resource_type}/{self.resource_id}>"
        )
