from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database.session import get_db
from backend.schemas.response import PatientResponseCreateSchema, PatientResponseSchema
from backend.services.screening_service import ScreeningService
from backend.core.exceptions import ResourceNotFoundError

router = APIRouter(prefix="/responses", tags=["responses"])

@router.post("", response_model=PatientResponseSchema, status_code=status.HTTP_201_CREATED)
def submit_response(payload: PatientResponseCreateSchema, db: Session = Depends(get_db)):
    service = ScreeningService(db)
    try:
        response = service.submit_response(
            session_id=payload.session_id,
            question_id=payload.question_id,
            answer=payload.answer,
        )
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return PatientResponseSchema.model_validate(response.to_dict())
