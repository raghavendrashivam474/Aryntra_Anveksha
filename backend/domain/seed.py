"""
backend/domain/seed.py
-----------------------
Placeholder screening questions for development and testing.

These questions represent the initial clinical questionnaire.
The clinical team will review and replace content before production.

This module has no side effects on import — it only defines data.
The workflow layer (BT-103) is responsible for loading these into
whatever storage mechanism is chosen.

Usage:
    from backend.domain.seed import SCREENING_QUESTIONS

    for question in SCREENING_QUESTIONS:
        # question is a fully constructed ScreeningQuestion
        ...
"""

from __future__ import annotations

from backend.domain.question import ScreeningQuestion
from backend.domain.enums import AnswerType, QuestionCategory


SCREENING_QUESTIONS: list[ScreeningQuestion] = [
    # ----------------------------------------------------------------
    # Lifestyle
    # ----------------------------------------------------------------
    ScreeningQuestion(
        id="q_001",
        question="Do you currently smoke or use tobacco products?",
        category=QuestionCategory.LIFESTYLE,
        answer_type=AnswerType.YES_NO,
        weight=12.0,
        required=True,
        order=1,
    ),
    ScreeningQuestion(
        id="q_002",
        question="How many units of alcohol do you consume per week?",
        category=QuestionCategory.LIFESTYLE,
        answer_type=AnswerType.NUMERIC,
        weight=8.0,
        required=True,
        order=2,
    ),
    ScreeningQuestion(
        id="q_003",
        question="How would you describe your level of physical activity?",
        category=QuestionCategory.LIFESTYLE,
        answer_type=AnswerType.CHOICE,
        weight=10.0,
        required=True,
        order=3,
        options=["sedentary", "lightly_active", "moderately_active", "very_active"],
    ),
    # ----------------------------------------------------------------
    # Diabetes
    # ----------------------------------------------------------------
    ScreeningQuestion(
        id="q_004",
        question="Has a doctor ever told you that you have diabetes or pre-diabetes?",
        category=QuestionCategory.DIABETES,
        answer_type=AnswerType.YES_NO,
        weight=15.0,
        required=True,
        order=4,
    ),
    ScreeningQuestion(
        id="q_005",
        question="Do you frequently experience excessive thirst or frequent urination?",
        category=QuestionCategory.DIABETES,
        answer_type=AnswerType.YES_NO,
        weight=10.0,
        required=True,
        order=5,
    ),
    # ----------------------------------------------------------------
    # Cardiovascular
    # ----------------------------------------------------------------
    ScreeningQuestion(
        id="q_006",
        question="Do you have a history of heart disease or stroke?",
        category=QuestionCategory.CARDIOVASCULAR,
        answer_type=AnswerType.YES_NO,
        weight=20.0,
        required=True,
        order=6,
    ),
    ScreeningQuestion(
        id="q_007",
        question="What is your resting blood pressure (systolic)?",
        category=QuestionCategory.CARDIOVASCULAR,
        answer_type=AnswerType.NUMERIC,
        weight=12.0,
        required=False,
        order=7,
    ),
    # ----------------------------------------------------------------
    # Respiratory
    # ----------------------------------------------------------------
    ScreeningQuestion(
        id="q_008",
        question="Do you experience shortness of breath during light activity?",
        category=QuestionCategory.RESPIRATORY,
        answer_type=AnswerType.YES_NO,
        weight=10.0,
        required=True,
        order=8,
    ),
    ScreeningQuestion(
        id="q_009",
        question="Have you been diagnosed with asthma or COPD?",
        category=QuestionCategory.RESPIRATORY,
        answer_type=AnswerType.YES_NO,
        weight=12.0,
        required=True,
        order=9,
    ),
    # ----------------------------------------------------------------
    # General
    # ----------------------------------------------------------------
    ScreeningQuestion(
        id="q_010",
        question=(
            "On a scale of 1 to 10, how would you rate your "
            "overall health today?"
        ),
        category=QuestionCategory.GENERAL,
        answer_type=AnswerType.SCALE,
        weight=5.0,
        required=True,
        order=10,
    ),
]
