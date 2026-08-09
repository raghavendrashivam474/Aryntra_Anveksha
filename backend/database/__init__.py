from __future__ import annotations
from backend.database.base import Base
from backend.database.connection import engine
from backend.database.models import (
    PatientModel,
    PatientResponseModel,
    RecommendationModel,
    RiskAssessmentModel,
    ScreeningQuestionModel,
    ScreeningSessionModel,
)
from backend.database.session import get_db, get_session

__all__ = [
    "Base", "engine", "get_session", "get_db",
    "PatientModel", "ScreeningSessionModel", "ScreeningQuestionModel",
    "PatientResponseModel", "RiskAssessmentModel", "RecommendationModel",
]

from backend.audit.db_models import AuditEventModel  # noqa: F401 — registers table with Base
