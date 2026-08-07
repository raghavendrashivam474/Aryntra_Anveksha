"""
backend/schemas/question.py
----------------------------
Pydantic schema for the ScreeningQuestion domain entity.

Questions are authored by clinical staff — there is no
QuestionCreateSchema exposed to patients in this milestone.
"""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from backend.domain.enums import AnswerType, QuestionCategory


class ScreeningQuestionSchema(BaseModel):
    """Output schema representing a screening question."""

    id: str
    question: str
    category: QuestionCategory
    answer_type: AnswerType
    weight: float
    required: bool
    order: int
    options: Optional[list[str]]

    model_config = {"from_attributes": True}
