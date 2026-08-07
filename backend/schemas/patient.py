"""
backend/schemas/patient.py
---------------------------
Pydantic schemas for the Patient domain entity.

PatientCreateSchema : Validates input when creating a new patient.
PatientSchema       : Represents a patient record returned in responses.

Pydantic v2 is used throughout. Fields use strict typing where
appropriate to prevent silent coercion of wrong types.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from backend.domain.enums import Gender


class PatientCreateSchema(BaseModel):
    """
    Input schema for creating a new Patient.

    All fields that are required on Patient are required here.
    id and timestamps are NOT accepted from the caller —
    they are assigned by the system.
    """

    full_name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Patient full legal name.",
    )
    age: int = Field(
        ...,
        ge=0,
        le=150,
        description="Patient age in years.",
    )
    gender: Gender = Field(
        ...,
        description="Patient gender.",
    )
    phone_number: Optional[str] = Field(
        default=None,
        description="Contact phone number. Optional.",
    )
    email: Optional[str] = Field(
        default=None,
        description="Email address. Optional.",
    )

    @field_validator("full_name", mode="before")
    @classmethod
    def strip_full_name(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value

    model_config = {"extra": "forbid"}


class PatientSchema(BaseModel):
    """
    Output schema representing a patient record.

    Returned by API responses. Constructed from a Patient domain entity
    via PatientSchema.model_validate(patient.to_dict()).
    """

    id: str
    full_name: str
    age: int
    gender: Gender
    phone_number: Optional[str]
    email: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
