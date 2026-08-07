from __future__ import annotations
import json
from sqlalchemy.orm import Session
from backend.domain.question import ScreeningQuestion
from backend.domain.enums import AnswerType, QuestionCategory
from backend.database.models import ScreeningQuestionModel
from backend.core.exceptions import ResourceNotFoundError

class QuestionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, question: ScreeningQuestion) -> ScreeningQuestion:
        existing = self._session.get(ScreeningQuestionModel, question.id)
        if existing:
            existing.question    = question.question
            existing.category    = question.category.value
            existing.answer_type = question.answer_type.value
            existing.weight      = question.weight
            existing.required    = question.required
            existing.order       = question.order
            existing.options     = json.dumps(question.options) if question.options else None
            model = existing
        else:
            model = self._to_model(question)
            self._session.add(model)
        self._session.flush()
        return self._to_entity(model)

    def save_many(self, questions: list[ScreeningQuestion]) -> list[ScreeningQuestion]:
        results = []
        for question in questions:
            existing = self._session.get(ScreeningQuestionModel, question.id)
            if not existing:
                model = self._to_model(question)
                self._session.add(model)
                results.append(question)
            else:
                results.append(self._to_entity(existing))
        self._session.flush()
        return results

    def get_by_id(self, question_id: str) -> ScreeningQuestion:
        model = self._session.get(ScreeningQuestionModel, question_id)
        if not model:
            raise ResourceNotFoundError(resource_type="screening_question", resource_id=question_id)
        return self._to_entity(model)

    def get_all(self) -> list[ScreeningQuestion]:
        models = (
            self._session.query(ScreeningQuestionModel)
            .order_by(ScreeningQuestionModel.order)
            .all()
        )
        return [self._to_entity(m) for m in models]

    def count(self) -> int:
        return self._session.query(ScreeningQuestionModel).count()

    @staticmethod
    def _to_model(entity: ScreeningQuestion) -> ScreeningQuestionModel:
        return ScreeningQuestionModel(
            id=entity.id, question=entity.question,
            category=entity.category.value, answer_type=entity.answer_type.value,
            weight=entity.weight, required=entity.required, order=entity.order,
            options=json.dumps(entity.options) if entity.options else None,
        )

    @staticmethod
    def _to_entity(model: ScreeningQuestionModel) -> ScreeningQuestion:
        options = json.loads(model.options) if model.options else None
        return ScreeningQuestion(
            id=model.id, question=model.question,
            category=QuestionCategory(model.category),
            answer_type=AnswerType(model.answer_type),
            weight=model.weight, required=model.required,
            order=model.order, options=options,
        )
