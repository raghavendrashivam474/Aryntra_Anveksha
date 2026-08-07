from __future__ import annotations
from sqlalchemy.orm import Session
from backend.domain.screening import ScreeningSession
from backend.domain.enums import RiskLevel, SessionStatus
from backend.database.models import ScreeningSessionModel
from backend.core.exceptions import ResourceNotFoundError

class ScreeningRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, screening: ScreeningSession) -> ScreeningSession:
        existing = self._session.get(ScreeningSessionModel, screening.id)
        if existing:
            existing.status        = screening.status.value
            existing.overall_score = screening.overall_score
            existing.risk_level    = screening.risk_level.value if screening.risk_level else None
            existing.completed_at  = screening.completed_at
            model = existing
        else:
            model = self._to_model(screening)
            self._session.add(model)
        self._session.flush()
        return self._to_entity(model)

    def get_by_id(self, session_id: str) -> ScreeningSession:
        model = self._session.get(ScreeningSessionModel, session_id)
        if not model:
            raise ResourceNotFoundError(resource_type="screening_session", resource_id=session_id)
        return self._to_entity(model)

    def get_by_patient_id(self, patient_id: str) -> list[ScreeningSession]:
        models = (
            self._session.query(ScreeningSessionModel)
            .filter(ScreeningSessionModel.patient_id == patient_id)
            .all()
        )
        return [self._to_entity(m) for m in models]

    def exists(self, session_id: str) -> bool:
        return self._session.get(ScreeningSessionModel, session_id) is not None

    @staticmethod
    def _to_model(entity: ScreeningSession) -> ScreeningSessionModel:
        return ScreeningSessionModel(
            id=entity.id,
            patient_id=entity.patient_id,
            started_at=entity.started_at,
            completed_at=entity.completed_at,
            status=entity.status.value,
            overall_score=entity.overall_score,
            risk_level=entity.risk_level.value if entity.risk_level else None,
        )

    @staticmethod
    def _to_entity(model: ScreeningSessionModel) -> ScreeningSession:
        # Convert string values from DB back to enum members
        # ScreeningSession.__post_init__ requires enum instances, not strings
        status     = SessionStatus(model.status)
        risk_level = RiskLevel(model.risk_level) if model.risk_level else None
        return ScreeningSession(
            id=model.id,
            patient_id=model.patient_id,
            started_at=model.started_at,
            completed_at=model.completed_at,
            status=status,
            overall_score=model.overall_score,
            risk_level=risk_level,
        )


    def get_all(self) -> list:
        """Return all screening sessions."""
        from backend.database.models import ScreeningSessionModel
        models = self._session.query(ScreeningSessionModel).all()
        return [self._to_entity(m) for m in models]
