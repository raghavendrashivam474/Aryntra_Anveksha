"""
backend/schemas/screening.py
-----------------------------
Pydantic schemas for the ScreeningSession domain entity.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from backend.domain.enums import RiskLevel, SessionStatus


class ScreeningSessionCreateSchema(BaseModel):
    """Input schema for starting a new screening session."""

    patient_id: str = Field(
        ...,
        min_length=1,
        description="ID of the patient undergoing screening.",
    )

    model_config = {"extra": "forbid"}


class ScreeningSessionSchema(BaseModel):
    """Output schema representing a screening session record."""

    id: str
    patient_id: str
    started_at: datetime
    completed_at: Optional[datetime]
    status: SessionStatus
    overall_score: Optional[float]
    risk_level: Optional[RiskLevel]

    model_config = {"from_attributes": True}
