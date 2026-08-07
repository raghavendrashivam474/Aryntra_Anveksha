from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database.session import get_db
from backend.schemas.screening import ScreeningSessionCreateSchema, ScreeningSessionSchema
from backend.schemas.assessment import RiskAssessmentSchema
from backend.schemas.recommendation import RecommendationSchema
from backend.services.screening_service import ScreeningService
from backend.core.exceptions import ResourceNotFoundError

router = APIRouter(prefix="/screenings", tags=["screenings"])

@router.post("", response_model=ScreeningSessionSchema, status_code=status.HTTP_201_CREATED)
def create_screening(payload: ScreeningSessionCreateSchema, db: Session = Depends(get_db)):
    service = ScreeningService(db)
    try:
        session = service.create_screening(patient_id=payload.patient_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exc.message)
    return ScreeningSessionSchema.model_validate(session.to_dict())

@router.get("/{session_id}", response_model=ScreeningSessionSchema)
def get_screening(session_id: str, db: Session = Depends(get_db)):
    service = ScreeningService(db)
    try:
        session = service.get_screening(session_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exc.message)
    return ScreeningSessionSchema.model_validate(session.to_dict())

@router.post("/{session_id}/complete")
def complete_screening(session_id: str, db: Session = Depends(get_db)):
    service = ScreeningService(db)
    try:
        result = service.complete_screening(session_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return {
        "session":         ScreeningSessionSchema.model_validate(result["session"].to_dict()).model_dump(),
        "assessment":      RiskAssessmentSchema.model_validate(result["assessment"].to_dict()).model_dump(),
        "recommendations": [
            RecommendationSchema.model_validate(r.to_dict()).model_dump()
            for r in result["recommendations"]
        ],
    }
