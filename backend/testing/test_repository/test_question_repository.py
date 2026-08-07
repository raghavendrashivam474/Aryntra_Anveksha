from __future__ import annotations
import pytest
from sqlalchemy.orm import Session
from backend.domain.question import ScreeningQuestion
from backend.domain.enums import AnswerType, QuestionCategory
from backend.repositories.question_repository import QuestionRepository
from backend.core.exceptions import ResourceNotFoundError

def make_question(**overrides) -> ScreeningQuestion:
    defaults = {
        "id": "q_001", "question": "Do you smoke?",
        "category": QuestionCategory.LIFESTYLE, "answer_type": AnswerType.YES_NO,
        "weight": 10.0, "required": True, "order": 1,
    }
    defaults.update(overrides)
    return ScreeningQuestion(**defaults)

class TestQuestionRepositorySave:
    def test_save_inserts_question(self, db_session: Session):
        repo  = QuestionRepository(db_session)
        saved = repo.save(make_question())
        assert saved.id == "q_001"
        assert saved.weight == 10.0

    def test_save_returns_domain_entity(self, db_session: Session):
        repo  = QuestionRepository(db_session)
        saved = repo.save(make_question())
        assert isinstance(saved, ScreeningQuestion)

    def test_save_choice_question_with_options(self, db_session: Session):
        repo  = QuestionRepository(db_session)
        q     = make_question(id="q_choice", answer_type=AnswerType.CHOICE, options=["Daily", "Weekly", "Never"])
        saved = repo.save(q)
        assert saved.options == ["Daily", "Weekly", "Never"]

class TestQuestionRepositoryGetAll:
    def test_get_all_empty(self, db_session: Session):
        assert QuestionRepository(db_session).get_all() == []

    def test_get_all_ordered_by_order(self, db_session: Session):
        repo = QuestionRepository(db_session)
        repo.save(make_question(id="q_b", order=2, question="Second?"))
        repo.save(make_question(id="q_a", order=1, question="First?"))
        results = repo.get_all()
        assert results[0].order == 1
        assert results[1].order == 2

class TestQuestionRepositorySaveMany:
    def test_save_many_inserts_all(self, db_session: Session):
        repo = QuestionRepository(db_session)
        questions = [
            make_question(id="q_m1", order=1, question="Q1?"),
            make_question(id="q_m2", order=2, question="Q2?"),
            make_question(id="q_m3", order=3, question="Q3?"),
        ]
        repo.save_many(questions)
        assert repo.count() == 3

    def test_save_many_is_idempotent(self, db_session: Session):
        repo      = QuestionRepository(db_session)
        questions = [make_question(id="q_idem", order=1, question="Idem?")]
        repo.save_many(questions)
        repo.save_many(questions)
        assert repo.count() == 1

class TestQuestionRepositoryCount:
    def test_count_empty(self, db_session: Session):
        assert QuestionRepository(db_session).count() == 0

    def test_count_after_insert(self, db_session: Session):
        repo = QuestionRepository(db_session)
        repo.save(make_question(id="q_c1", order=1))
        repo.save(make_question(id="q_c2", order=2, question="Another?"))
        assert repo.count() == 2
