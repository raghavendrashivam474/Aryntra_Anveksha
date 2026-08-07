from __future__ import annotations
from sqlalchemy.orm import Session
from backend.domain.patient import Patient
from backend.database.models import PatientModel
from backend.core.exceptions import ResourceNotFoundError

class PatientRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, patient: Patient) -> Patient:
        existing = self._session.get(PatientModel, patient.id)
        if existing:
            existing.full_name    = patient.full_name
            existing.age          = patient.age
            existing.gender       = patient.gender
            existing.phone_number = patient.phone_number
            existing.email        = patient.email
            existing.updated_at   = patient.updated_at
            model = existing
        else:
            model = self._to_model(patient)
            self._session.add(model)
        self._session.flush()
        return self._to_entity(model)

    def delete(self, patient_id: str) -> None:
        model = self._session.get(PatientModel, patient_id)
        if not model:
            raise ResourceNotFoundError(resource_type="patient", resource_id=patient_id)
        self._session.delete(model)
        self._session.flush()

    def get_by_id(self, patient_id: str) -> Patient:
        model = self._session.get(PatientModel, patient_id)
        if not model:
            raise ResourceNotFoundError(resource_type="patient", resource_id=patient_id)
        return self._to_entity(model)

    def get_all(self) -> list[Patient]:
        models = self._session.query(PatientModel).all()
        return [self._to_entity(m) for m in models]

    def exists(self, patient_id: str) -> bool:
        return self._session.get(PatientModel, patient_id) is not None

    @staticmethod
    def _to_model(entity: Patient) -> PatientModel:
        return PatientModel(
            id=entity.id, full_name=entity.full_name, age=entity.age,
            gender=entity.gender, phone_number=entity.phone_number,
            email=entity.email, created_at=entity.created_at, updated_at=entity.updated_at,
        )

    @staticmethod
    def _to_entity(model: PatientModel) -> Patient:
        return Patient(
            id=model.id, full_name=model.full_name, age=model.age,
            gender=model.gender, phone_number=model.phone_number,
            email=model.email, created_at=model.created_at, updated_at=model.updated_at,
        )
