from __future__ import annotations
from sqlalchemy.orm import Session
from backend.domain.response import PatientResponse
from backend.database.models import PatientResponseModel
from backend.core.exceptions import ResourceNotFoundError

class ResponseRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, response: PatientResponse) -> PatientResponse:
        existing = self._session.get(PatientResponseModel, response.id)
        if existing:
            existing.answer = response.answer
            existing.score  = response.score
            model = existing
        else:
            model = self._to_model(response)
            self._session.add(model)
        self._session.flush()
        return self._to_entity(model)

    def get_by_id(self, response_id: str) -> PatientResponse:
        model = self._session.get(PatientResponseModel, response_id)
        if not model:
            raise ResourceNotFoundError(resource_type="patient_response", resource_id=response_id)
        return self._to_entity(model)

    def get_by_session_id(self, session_id: str) -> list[PatientResponse]:
        models = (
            self._session.query(PatientResponseModel)
            .filter(PatientResponseModel.session_id == session_id)
            .all()
        )
        return [self._to_entity(m) for m in models]

    @staticmethod
    def _to_model(entity: PatientResponse) -> PatientResponseModel:
        return PatientResponseModel(
            id=entity.id, session_id=entity.session_id,
            question_id=entity.question_id, answer=entity.answer, score=entity.score,
        )

    @staticmethod
    def _to_entity(model: PatientResponseModel) -> PatientResponse:
        return PatientResponse(
            id=model.id, session_id=model.session_id,
            question_id=model.question_id, answer=model.answer, score=model.score,
        )


    def get_all(self) -> list:
        """Return all patient responses."""
        from backend.database.models import PatientResponseModel
        models = self._session.query(PatientResponseModel).all()
        return [self._to_entity(m) for m in models]
