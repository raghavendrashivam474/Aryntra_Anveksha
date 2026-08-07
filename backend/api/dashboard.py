"""
api/dashboard.py -- REST endpoints for Dashboard Analytics.
All repository imports are lazy inside _get_service().
"""

from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Query
from backend.analytics import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _get_service() -> DashboardService:
    """
    Build DashboardService from real repositories.
    Imports are lazy so tests can override this dependency.
    """
    from backend.database.session import get_db
    from backend.repositories.patient_repository import PatientRepository
    from backend.repositories.screening_repository import ScreeningRepository
    from backend.repositories.response_repository import ResponseRepository
    from backend.repositories.assessment_repository import AssessmentRepository
    from backend.repositories.recommendation_repository import RecommendationRepository

    raise NotImplementedError(
        "_get_service() requires DB wiring. Use app.dependency_overrides in tests."
    )


@router.get("/summary")
def get_summary(service: DashboardService = Depends(_get_service)):
    try:
        return service.get_dashboard().summary.to_dict()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/statistics")
def get_statistics(service: DashboardService = Depends(_get_service)):
    try:
        return service.get_dashboard().statistics.to_dict()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/charts")
def get_charts(service: DashboardService = Depends(_get_service)):
    try:
        return service.get_dashboard().charts.to_dict()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/trends")
def get_trends(days: int = Query(default=30, ge=7, le=365), service: DashboardService = Depends(_get_service)):
    try:
        return service.get_dashboard(trend_days=days).trends.to_dict()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/export")
def get_export(service: DashboardService = Depends(_get_service)):
    try:
        return service.get_export().to_dict()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc