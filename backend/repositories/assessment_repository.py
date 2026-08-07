from __future__ import annotations
from sqlalchemy.orm import Session
from backend.domain.assessment import RiskAssessment
from backend.domain.enums import RiskLevel
from backend.database.models import RiskAssessmentModel
from backend.core.exceptions import ResourceNotFoundError

class AssessmentRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, assessment: RiskAssessment) -> RiskAssessment:
        existing = self._session.get(RiskAssessmentModel, assessment.id)
        if existing:
            existing.total_score = assessment.total_score
            existing.risk_level  = assessment.risk_level.value
            model = existing
        else:
            model = self._to_model(assessment)
            self._session.add(model)
        self._session.flush()
        return self._to_entity(model)

    def get_by_id(self, assessment_id: str) -> RiskAssessment:
        model = self._session.get(RiskAssessmentModel, assessment_id)
        if not model:
            raise ResourceNotFoundError(resource_type="risk_assessment", resource_id=assessment_id)
        return self._to_entity(model)

    def get_by_session_id(self, session_id: str) -> RiskAssessment:
        model = (
            self._session.query(RiskAssessmentModel)
            .filter(RiskAssessmentModel.session_id == session_id)
            .first()
        )
        if not model:
            raise ResourceNotFoundError(resource_type="risk_assessment", resource_id=session_id)
        return self._to_entity(model)

    @staticmethod
    def _to_model(entity: RiskAssessment) -> RiskAssessmentModel:
        return RiskAssessmentModel(
            id=entity.id, session_id=entity.session_id,
            total_score=entity.total_score, risk_level=entity.risk_level.value,
            generated_at=entity.generated_at,
        )

    @staticmethod
    def _to_entity(model: RiskAssessmentModel) -> RiskAssessment:
        return RiskAssessment(
            id=model.id, session_id=model.session_id,
            total_score=model.total_score, risk_level=RiskLevel(model.risk_level),
            generated_at=model.generated_at,
        )


    def get_all(self) -> list:
        """Return all risk assessments."""
        from backend.database.models import RiskAssessmentModel
        models = self._session.query(RiskAssessmentModel).all()
        return [self._to_entity(m) for m in models]
