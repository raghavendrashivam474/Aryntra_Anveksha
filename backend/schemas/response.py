"""
backend/schemas/response.py
----------------------------
Pydantic schemas for the PatientResponse domain entity.
"""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class PatientResponseCreateSchema(BaseModel):
    """Input schema for submitting a patient answer to one question."""

    session_id: str = Field(..., min_length=1)
    question_id: str = Field(..., min_length=1)
    answer: str = Field(..., min_length=1, description="Raw answer as submitted.")

    model_config = {"extra": "forbid"}


class PatientResponseSchema(BaseModel):
    """Output schema representing a recorded patient response."""

    id: str
    session_id: str
    question_id: str
    answer: str
    score: Optional[float]

    model_config = {"from_attributes": True}
