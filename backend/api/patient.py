from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database.session import get_db
from backend.schemas.patient import PatientCreateSchema, PatientSchema
from backend.services.screening_service import ScreeningService
from backend.core.exceptions import ResourceNotFoundError

router = APIRouter(prefix="/patients", tags=["patients"])

@router.post("", response_model=PatientSchema, status_code=status.HTTP_201_CREATED)
def create_patient(payload: PatientCreateSchema, db: Session = Depends(get_db)) -> PatientSchema:
    service = ScreeningService(db)
    patient = service.create_patient(
        full_name=payload.full_name,
        age=payload.age,
        gender=payload.gender.value,
        email=payload.email,
        phone_number=payload.phone_number,
    )
    return PatientSchema.model_validate(patient.to_dict())

@router.get("/{patient_id}", response_model=PatientSchema)
def get_patient(patient_id: str, db: Session = Depends(get_db)) -> PatientSchema:
    service = ScreeningService(db)
    try:
        patient = service.get_patient(patient_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exc.message)
    return PatientSchema.model_validate(patient.to_dict())
