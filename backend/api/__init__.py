from __future__ import annotations
from backend.api.health import router as health_router
from backend.api.patient import router as patient_router
from backend.api.screening import router as screening_router
from backend.api.question import router as question_router
from backend.api.response import router as response_router

__all__ = [
    "health_router", "patient_router", "screening_router",
    "question_router", "response_router",
]
