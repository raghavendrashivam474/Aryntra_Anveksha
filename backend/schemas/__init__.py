"""
backend/schemas
---------------
Pydantic schema layer for the AI Health Screening System.

Schemas are the boundary between the outside world and the domain.
They validate external input and serialise domain entities for output.

Each schema module mirrors a domain entity module:
    schemas/patient.py       <->  domain/patient.py
    schemas/screening.py     <->  domain/screening.py
    schemas/question.py      <->  domain/question.py
    schemas/response.py      <->  domain/response.py
    schemas/assessment.py    <->  domain/assessment.py
    schemas/recommendation.py <-> domain/recommendation.py

Schemas are NOT domain objects — they do not contain business logic.
Schemas are NOT ORM models — they do not talk to a database.

BT-103 (Screening Workflow) will wire schemas to API endpoints.
"""

from __future__ import annotations

from backend.schemas.patient import PatientSchema, PatientCreateSchema
from backend.schemas.screening import ScreeningSessionSchema, ScreeningSessionCreateSchema
from backend.schemas.question import ScreeningQuestionSchema
from backend.schemas.response import PatientResponseSchema, PatientResponseCreateSchema
from backend.schemas.assessment import RiskAssessmentSchema
from backend.schemas.recommendation import RecommendationSchema

__all__ = [
    "PatientSchema",
    "PatientCreateSchema",
    "ScreeningSessionSchema",
    "ScreeningSessionCreateSchema",
    "ScreeningQuestionSchema",
    "PatientResponseSchema",
    "PatientResponseCreateSchema",
    "RiskAssessmentSchema",
    "RecommendationSchema",
]
