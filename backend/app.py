from __future__ import annotations
from fastapi import FastAPI
from backend.database.base import Base
from backend.database.connection import engine
from backend.api import (
    health_router, patient_router, screening_router,
    question_router, response_router,
)

def create_app() -> FastAPI:
    application = FastAPI(
        title="AI Health Screening System",
        description="Deterministic health screening API - M3 Screening Workflow",
        version="0.3.0",
    )
    Base.metadata.create_all(bind=engine)
    application.include_router(health_router)
    application.include_router(patient_router)
    application.include_router(screening_router)
    application.include_router(question_router)
    application.include_router(response_router)
    return application

app = create_app()
