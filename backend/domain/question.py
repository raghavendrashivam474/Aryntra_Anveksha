"""
backend/domain/question.py
---------------------------
Screening Question domain entity.

Represents a single question presented during a health screening session.

Responsibilities:
    - Define the question text, category, and expected answer format
    - Carry a weight used by the scoring engine
    - Record display ordering

Questions are authored by clinical staff and seeded into the system.
They are read-only during a screening session — no patient interaction
modifies question definitions.

This is a pure Python dataclass. No ORM, no database I/O.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from backend.domain.enums import AnswerType, QuestionCategory


@dataclass
class ScreeningQuestion:
    """
    One question in the health screening questionnaire.

    Attributes:
        id:          Unique question identifier.
        question:    The question text shown to the patient.
        category:    Clinical category (e.g. DIABETES, CARDIOVASCULAR).
        answer_type: Expected answer format (e.g. YES_NO, SCALE, NUMERIC).
        weight:      Scoring weight applied to the answer. Must be >= 0.
        required:    Whether the question must be answered to complete screening.
        order:       Display order within the questionnaire. Must be >= 1.
        options:     For CHOICE answer_type — list of valid option strings.
                     None for all other answer types.

    Example:
        question = ScreeningQuestion(
            id="q_001",
            question="Do you smoke?",
            category=QuestionCategory.LIFESTYLE,
            answer_type=AnswerType.YES_NO,
            weight=10.0,
            required=True,
            order=1,
        )
    """

    id: str
    question: str
    category: QuestionCategory
    answer_type: AnswerType
    weight: float
    required: bool
    order: int
    options: Optional[list[str]] = None

    def __post_init__(self) -> None:
        self._validate_id()
        self._validate_question()
        self._validate_category()
        self._validate_answer_type()
        self._validate_weight()
        self._validate_required()
        self._validate_order()
        self._validate_options()

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------

    def _validate_id(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("ScreeningQuestion.id must be a non-empty string.")

    def _validate_question(self) -> None:
        if not isinstance(self.question, str) or not self.question.strip():
            raise ValueError(
                "ScreeningQuestion.question must be a non-empty string."
            )
        if len(self.question.strip()) > 1000:
            raise ValueError(
                "ScreeningQuestion.question must not exceed 1000 characters."
            )

    def _validate_category(self) -> None:
        if not isinstance(self.category, QuestionCategory):
            raise ValueError(
                f"ScreeningQuestion.category must be a QuestionCategory enum member. "
                f"Received: {self.category!r}"
            )

    def _validate_answer_type(self) -> None:
        if not isinstance(self.answer_type, AnswerType):
            raise ValueError(
                f"ScreeningQuestion.answer_type must be an AnswerType enum member. "
                f"Received: {self.answer_type!r}"
            )

    def _validate_weight(self) -> None:
        if isinstance(self.weight, bool):
            raise ValueError("ScreeningQuestion.weight must be a numeric value.")
        if not isinstance(self.weight, (int, float)):
            raise ValueError("ScreeningQuestion.weight must be a numeric value.")
        if self.weight < 0:
            raise ValueError(
                f"ScreeningQuestion.weight must be >= 0. Received: {self.weight}"
            )

    def _validate_required(self) -> None:
        if not isinstance(self.required, bool):
            raise ValueError("ScreeningQuestion.required must be a boolean.")

    def _validate_order(self) -> None:
        if isinstance(self.order, bool):
            raise ValueError("ScreeningQuestion.order must be a positive integer.")
        if not isinstance(self.order, int) or self.order < 1:
            raise ValueError(
                f"ScreeningQuestion.order must be a positive integer >= 1. "
                f"Received: {self.order}"
            )

    def _validate_options(self) -> None:
        if self.answer_type == AnswerType.CHOICE:
            if not self.options or not isinstance(self.options, list):
                raise ValueError(
                    "ScreeningQuestion.options must be a non-empty list "
                    "when answer_type is CHOICE."
                )
            for opt in self.options:
                if not isinstance(opt, str) or not opt.strip():
                    raise ValueError(
                        "Every item in ScreeningQuestion.options must be "
                        "a non-empty string."
                    )
        else:
            # options is allowed but ignored for non-CHOICE types
            pass

    # ------------------------------------------------------------------
    # Domain behaviour
    # ------------------------------------------------------------------

    def is_boolean(self) -> bool:
        """Return True if this question expects a yes/no answer."""
        return self.answer_type == AnswerType.YES_NO

    def is_numeric(self) -> bool:
        """Return True if this question expects a numeric answer."""
        return self.answer_type in (AnswerType.NUMERIC, AnswerType.SCALE)

    def to_dict(self) -> dict:
        """Serialise to a plain dictionary."""
        return {
            "id": self.id,
            "question": self.question,
            "category": self.category.value,
            "answer_type": self.answer_type.value,
            "weight": self.weight,
            "required": self.required,
            "order": self.order,
            "options": self.options,
        }

    def __repr__(self) -> str:
        return (
            f"ScreeningQuestion(id={self.id!r}, category={self.category.value!r}, "
            f"answer_type={self.answer_type.value!r}, order={self.order})"
        )
