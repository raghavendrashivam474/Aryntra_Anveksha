from __future__ import annotations
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.audit.db_models import AuditEventModel  # noqa: F401 — registers table with Base
from backend.database.base import Base
from backend.database.connection import engine
from backend.api import (
    health_router, patient_router, screening_router,
    question_router, response_router,
)
from backend.api.audit import router as audit_router
from backend.api.dashboard import router as dashboard_router


def create_app() -> FastAPI:
    application = FastAPI(
        title="Aryntra Anveksha",
        description="AI-powered health screening API — M9 Dashboard & Analytics",
        version="0.9.0",
    )

    # --- CORS ----------------------------------------------------------------
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    Base.metadata.create_all(bind=engine)
    application.include_router(health_router)
    application.include_router(patient_router)
    application.include_router(screening_router)
    application.include_router(question_router)
    application.include_router(response_router)
    application.include_router(audit_router)
    application.include_router(dashboard_router)
    return application


app = create_app()
