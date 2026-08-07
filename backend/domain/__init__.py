"""
backend/domain
--------------
Healthcare domain model for the AI Health Screening System.

This package defines the core entities the application understands.
No API logic, no AI inference, and no persistence live here.

Public API:

    Entities:
        Patient
        ScreeningSession
        ScreeningQuestion
        PatientResponse
        RiskAssessment
        Recommendation

    Enums:
        Gender
        SessionStatus
        RiskLevel
        QuestionCategory
        AnswerType
        RecommendationPriority

    Scoring:
        classify_risk
        RISK_THRESHOLD_LOW_MAX
        RISK_THRESHOLD_MEDIUM_MAX

Domain flow:
    Patient → ScreeningSession → ScreeningQuestion → PatientResponse
           → RiskAssessment → Recommendation
"""

from __future__ import annotations

from backend.domain.enums import (
    AnswerType,
    Gender,
    QuestionCategory,
    RecommendationPriority,
    RiskLevel,
    SessionStatus,
)
from backend.domain.patient import Patient
from backend.domain.screening import ScreeningSession
from backend.domain.question import ScreeningQuestion
from backend.domain.response import PatientResponse
from backend.domain.assessment import (
    RiskAssessment,
    classify_risk,
    RISK_THRESHOLD_LOW_MAX,
    RISK_THRESHOLD_MEDIUM_MAX,
)
from backend.domain.recommendation import Recommendation

__all__ = [
    # Entities
    "Patient",
    "ScreeningSession",
    "ScreeningQuestion",
    "PatientResponse",
    "RiskAssessment",
    "Recommendation",
    # Enums
    "Gender",
    "SessionStatus",
    "RiskLevel",
    "QuestionCategory",
    "AnswerType",
    "RecommendationPriority",
    # Scoring
    "classify_risk",
    "RISK_THRESHOLD_LOW_MAX",
    "RISK_THRESHOLD_MEDIUM_MAX",
]
