from __future__ import annotations
from sqlalchemy.orm import Session
from backend.domain.recommendation import Recommendation
from backend.domain.enums import RecommendationPriority
from backend.database.models import RecommendationModel
from backend.core.exceptions import ResourceNotFoundError

class RecommendationRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, recommendation: Recommendation) -> Recommendation:
        existing = self._session.get(RecommendationModel, recommendation.id)
        if existing:
            existing.title       = recommendation.title
            existing.description = recommendation.description
            existing.priority    = recommendation.priority.value
            model = existing
        else:
            model = self._to_model(recommendation)
            self._session.add(model)
        self._session.flush()
        return self._to_entity(model)

    def save_many(self, recommendations: list[Recommendation]) -> list[Recommendation]:
        return [self.save(r) for r in recommendations]

    def get_by_id(self, recommendation_id: str) -> Recommendation:
        model = self._session.get(RecommendationModel, recommendation_id)
        if not model:
            raise ResourceNotFoundError(resource_type="recommendation", resource_id=recommendation_id)
        return self._to_entity(model)

    def get_by_assessment_id(self, assessment_id: str) -> list[Recommendation]:
        models = (
            self._session.query(RecommendationModel)
            .filter(RecommendationModel.assessment_id == assessment_id)
            .all()
        )
        return [self._to_entity(m) for m in models]

    @staticmethod
    def _to_model(entity: Recommendation) -> RecommendationModel:
        return RecommendationModel(
            id=entity.id, assessment_id=entity.assessment_id,
            title=entity.title, description=entity.description,
            priority=entity.priority.value,
        )

    @staticmethod
    def _to_entity(model: RecommendationModel) -> Recommendation:
        return Recommendation(
            id=model.id, assessment_id=model.assessment_id,
            title=model.title, description=model.description,
            priority=RecommendationPriority(model.priority),
        )


    def get_all(self) -> list:
        """Return all recommendations."""
        from backend.database.models import RecommendationModel
        models = self._session.query(RecommendationModel).all()
        return [self._to_entity(m) for m in models]
