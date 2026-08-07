"""
backend/schemas/assessment.py
------------------------------
Pydantic schema for the RiskAssessment domain entity.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from backend.domain.enums import RiskLevel


class RiskAssessmentSchema(BaseModel):
    """Output schema representing a completed risk assessment."""

    id: str
    session_id: str
    total_score: float
    risk_level: RiskLevel
    generated_at: datetime

    model_config = {"from_attributes": True}
