from __future__ import annotations
from fastapi import APIRouter

router = APIRouter(tags=["health"])

@router.get("/health", summary="Health check")
def health_check() -> dict:
    return {
        "status":    "ok",
        "milestone": "M3 - Screening Workflow",
        "domain":    "loaded",
        "api":       "operational",
    }
