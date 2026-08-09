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


def create_app() -> FastAPI:
    application = FastAPI(
        title="Aryntra Anveksha",
        description="AI-powered health screening API — M8 Audit & Compliance",
        version="0.8.0",
    )

    # --- CORS ----------------------------------------------------------------
    # Frontend runs at http://localhost:3000 during development.
    # Allows preflight OPTIONS + all standard verbs from the Next.js dev server.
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
    return application


app = create_app()