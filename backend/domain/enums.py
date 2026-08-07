"""
backend/domain/enums.py
-----------------------
Enumeration types for the healthcare domain.

These enums define the controlled vocabularies used across all
domain entities. Every valid state, category, and level is
declared here and imported by the entity modules.

Design:
    - Use (str, Enum) so values serialise naturally to strings
    - No business logic lives in this file
    - All domain modules import from here — never from each other
      in a way that creates circular dependencies
"""

from __future__ import annotations

from enum import Enum


class Gender(str, Enum):
    """
    Biological sex as recorded for clinical screening purposes.

    PREFER_NOT_TO_SAY is included to avoid forcing disclosure
    while still permitting the record to exist.
    """

    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class SessionStatus(str, Enum):
    """
    Lifecycle state of a screening session.

    Transitions:
        IN_PROGRESS  →  COMPLETED
        IN_PROGRESS  →  ABANDONED
        COMPLETED    →  (terminal)
        ABANDONED    →  (terminal)
    """

    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class RiskLevel(str, Enum):
    """
    Deterministic risk classification produced by the scoring engine.

    Thresholds (placeholder — will be tuned by clinical team):
        LOW     :  0 – 25
        MEDIUM  : 26 – 60
        HIGH    : 61+

    These thresholds are defined in backend/domain/assessment.py.
    The AI engine (BT-104) may augment or replace this classification.
    """

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class QuestionCategory(str, Enum):
    """
    Clinical category a screening question belongs to.

    Categories allow questions to be grouped for reporting and
    weighted differently during score computation.
    """

    LIFESTYLE = "lifestyle"
    DIABETES = "diabetes"
    CARDIOVASCULAR = "cardiovascular"
    RESPIRATORY = "respiratory"
    GENERAL = "general"


class AnswerType(str, Enum):
    """
    The expected input format for a screening question.

    Used by the presentation layer (BT-103) to render the
    correct input control and by the scoring engine to
    interpret the raw answer string correctly.

    YES_NO    : Boolean choice — "yes" or "no"
    SCALE     : Integer on a defined range (e.g. 1–10)
    TEXT      : Free-form text (not scored numerically)
    NUMERIC   : Decimal or integer value (e.g. BMI, blood pressure)
    CHOICE    : Single selection from a predefined list
    """

    YES_NO = "yes_no"
    SCALE = "scale"
    TEXT = "text"
    NUMERIC = "numeric"
    CHOICE = "choice"


class RecommendationPriority(str, Enum):
    """
    Urgency level of a recommendation.

    HIGH     : Requires immediate attention (e.g. seek emergency care)
    MEDIUM   : Should act within days to weeks
    LOW      : General lifestyle advice
    """

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
