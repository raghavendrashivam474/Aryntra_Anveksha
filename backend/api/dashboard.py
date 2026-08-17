"""
api/dashboard.py -- REST endpoints for Dashboard Analytics.
"""

from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from backend.analytics import DashboardService
from backend.database.session import get_db
from backend.repositories.patient_repository import PatientRepository
from backend.repositories.screening_repository import ScreeningRepository
from backend.repositories.response_repository import ResponseRepository
from backend.repositories.assessment_repository import AssessmentRepository
from backend.repositories.recommendation_repository import RecommendationRepository

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _get_service(db: Session = Depends(get_db)) -> DashboardService:
    """
    Build DashboardService wired to the real database session.
    No AI assessment repository exists yet — passed as None.
    DashboardService handles ai_assessment_repo=None gracefully.
    """
    return DashboardService(
        patient_repo=PatientRepository(db),
        session_repo=ScreeningRepository(db),
        response_repo=ResponseRepository(db),
        assessment_repo=AssessmentRepository(db),
        recommendation_repo=RecommendationRepository(db),
        ai_assessment_repo=None,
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
def get_trends(
    days: int = Query(default=30, ge=7, le=365),
    service: DashboardService = Depends(_get_service),
):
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
