"""
test_enums.py
-------------
Unit tests for backend.domain.enums

Verifies that all enum members exist with the correct values
and that the enums behave correctly as (str, Enum) types.
"""

from __future__ import annotations

import pytest

from backend.domain.enums import (
    AnswerType,
    Gender,
    QuestionCategory,
    RecommendationPriority,
    RiskLevel,
    SessionStatus,
)


class TestGender:

    def test_all_members_exist(self):
        assert Gender.MALE.value == "male"
        assert Gender.FEMALE.value == "female"
        assert Gender.OTHER.value == "other"
        assert Gender.PREFER_NOT_TO_SAY.value == "prefer_not_to_say"

    def test_is_string_comparable(self):
        assert Gender.MALE == "male"

    def test_construct_from_string(self):
        assert Gender("female") == Gender.FEMALE


class TestSessionStatus:

    def test_all_members_exist(self):
        assert SessionStatus.IN_PROGRESS.value == "in_progress"
        assert SessionStatus.COMPLETED.value == "completed"
        assert SessionStatus.ABANDONED.value == "abandoned"

    def test_is_string_comparable(self):
        assert SessionStatus.COMPLETED == "completed"


class TestRiskLevel:

    def test_all_members_exist(self):
        assert RiskLevel.LOW.value == "low"
        assert RiskLevel.MEDIUM.value == "medium"
        assert RiskLevel.HIGH.value == "high"

    def test_is_string_comparable(self):
        assert RiskLevel.HIGH == "high"


class TestQuestionCategory:

    def test_all_members_exist(self):
        assert QuestionCategory.LIFESTYLE.value == "lifestyle"
        assert QuestionCategory.DIABETES.value == "diabetes"
        assert QuestionCategory.CARDIOVASCULAR.value == "cardiovascular"
        assert QuestionCategory.RESPIRATORY.value == "respiratory"
        assert QuestionCategory.GENERAL.value == "general"


class TestAnswerType:

    def test_all_members_exist(self):
        assert AnswerType.YES_NO.value == "yes_no"
        assert AnswerType.SCALE.value == "scale"
        assert AnswerType.TEXT.value == "text"
        assert AnswerType.NUMERIC.value == "numeric"
        assert AnswerType.CHOICE.value == "choice"


class TestRecommendationPriority:

    def test_all_members_exist(self):
        assert RecommendationPriority.HIGH.value == "high"
        assert RecommendationPriority.MEDIUM.value == "medium"
        assert RecommendationPriority.LOW.value == "low"

    def test_is_string_comparable(self):
        assert RecommendationPriority.HIGH == "high"
