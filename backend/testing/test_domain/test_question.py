"""
test_question.py
----------------
Unit tests for backend.domain.question.ScreeningQuestion
"""

from __future__ import annotations

import pytest

from backend.domain.question import ScreeningQuestion
from backend.domain.enums import AnswerType, QuestionCategory


def make_question(**overrides) -> ScreeningQuestion:
    defaults = {
        "id": "q_001",
        "question": "Do you smoke?",
        "category": QuestionCategory.LIFESTYLE,
        "answer_type": AnswerType.YES_NO,
        "weight": 10.0,
        "required": True,
        "order": 1,
    }
    defaults.update(overrides)
    return ScreeningQuestion(**defaults)


class TestScreeningQuestionValidConstruction:

    def test_basic_construction(self):
        q = make_question()
        assert q.id == "q_001"
        assert q.question == "Do you smoke?"
        assert q.category == QuestionCategory.LIFESTYLE
        assert q.answer_type == AnswerType.YES_NO
        assert q.weight == 10.0
        assert q.required is True
        assert q.order == 1

    def test_options_default_none(self):
        q = make_question()
        assert q.options is None

    def test_choice_type_with_options(self):
        q = make_question(
            answer_type=AnswerType.CHOICE,
            options=["a", "b", "c"],
        )
        assert q.options == ["a", "b", "c"]

    def test_weight_zero_is_valid(self):
        q = make_question(weight=0.0)
        assert q.weight == 0.0

    def test_all_categories(self):
        for category in QuestionCategory:
            q = make_question(category=category)
            assert q.category == category

    def test_all_answer_types_except_choice(self):
        for answer_type in (
            AnswerType.YES_NO,
            AnswerType.SCALE,
            AnswerType.TEXT,
            AnswerType.NUMERIC,
        ):
            q = make_question(answer_type=answer_type)
            assert q.answer_type == answer_type


class TestScreeningQuestionValidation:

    def test_empty_id_raises(self):
        with pytest.raises(ValueError, match="id"):
            make_question(id="")

    def test_empty_question_raises(self):
        with pytest.raises(ValueError, match="question"):
            make_question(question="")

    def test_question_over_1000_chars_raises(self):
        with pytest.raises(ValueError, match="question"):
            make_question(question="Q" * 1001)

    def test_invalid_category_raises(self):
        with pytest.raises(ValueError, match="category"):
            make_question(category="lifestyle")

    def test_invalid_answer_type_raises(self):
        with pytest.raises(ValueError, match="answer_type"):
            make_question(answer_type="yes_no")

    def test_negative_weight_raises(self):
        with pytest.raises(ValueError, match="weight"):
            make_question(weight=-1.0)

    def test_bool_weight_raises(self):
        with pytest.raises(ValueError, match="weight"):
            make_question(weight=True)

    def test_order_zero_raises(self):
        with pytest.raises(ValueError, match="order"):
            make_question(order=0)

    def test_negative_order_raises(self):
        with pytest.raises(ValueError, match="order"):
            make_question(order=-1)

    def test_bool_order_raises(self):
        with pytest.raises(ValueError, match="order"):
            make_question(order=True)

    def test_non_bool_required_raises(self):
        with pytest.raises(ValueError, match="required"):
            make_question(required="yes")

    def test_choice_without_options_raises(self):
        with pytest.raises(ValueError, match="options"):
            make_question(answer_type=AnswerType.CHOICE, options=None)

    def test_choice_with_empty_options_raises(self):
        with pytest.raises(ValueError, match="options"):
            make_question(answer_type=AnswerType.CHOICE, options=[])

    def test_choice_with_blank_option_raises(self):
        with pytest.raises(ValueError, match="options"):
            make_question(answer_type=AnswerType.CHOICE, options=["a", ""])


class TestScreeningQuestionBehaviour:

    def test_is_boolean_yes_no(self):
        q = make_question(answer_type=AnswerType.YES_NO)
        assert q.is_boolean() is True

    def test_is_boolean_false_for_others(self):
        q = make_question(answer_type=AnswerType.SCALE)
        assert q.is_boolean() is False

    def test_is_numeric_scale(self):
        q = make_question(answer_type=AnswerType.SCALE)
        assert q.is_numeric() is True

    def test_is_numeric_numeric(self):
        q = make_question(answer_type=AnswerType.NUMERIC)
        assert q.is_numeric() is True

    def test_is_numeric_false_for_text(self):
        q = make_question(answer_type=AnswerType.TEXT)
        assert q.is_numeric() is False

    def test_to_dict_contains_all_keys(self):
        q = make_question()
        d = q.to_dict()
        expected = {
            "id", "question", "category", "answer_type",
            "weight", "required", "order", "options",
        }
        assert set(d.keys()) == expected

    def test_to_dict_enum_values_are_strings(self):
        q = make_question()
        d = q.to_dict()
        assert d["category"] == "lifestyle"
        assert d["answer_type"] == "yes_no"
