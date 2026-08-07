"""
backend/domain/recommendation.py
----------------------------------
Recommendation domain entity.

Represents clinical advice returned after a risk assessment.

Responsibilities:
    - Carry a title, description, and priority for one piece of advice
    - Link back to the assessment that generated it
    - Serve as the output surface that BT-104 (AI engine) will populate

In this milestone, recommendations are static and rule-based.
BT-104 will replace the generation logic with AI-produced content
while keeping this entity unchanged.

This is a pure Python dataclass. No ORM, no AI, no database I/O.
"""

from __future__ import annotations

from dataclasses import dataclass

from backend.domain.enums import RecommendationPriority


@dataclass
class Recommendation:
    """
    One piece of clinical advice linked to a risk assessment.

    Attributes:
        id:            Unique recommendation identifier.
        assessment_id: Foreign key to RiskAssessment.id.
        title:         Short headline for the recommendation.
        description:   Full advice text shown to the patient.
        priority:      Urgency level — HIGH, MEDIUM, or LOW.

    Example:
        rec = Recommendation(
            id="rec_001",
            assessment_id="asmnt_001",
            title="Schedule a GP appointment",
            description=(
                "Your screening results indicate elevated cardiovascular risk. "
                "Please book an appointment with your GP within the next two weeks."
            ),
            priority=RecommendationPriority.HIGH,
        )
    """

    id: str
    assessment_id: str
    title: str
    description: str
    priority: RecommendationPriority

    def __post_init__(self) -> None:
        self._validate_id()
        self._validate_assessment_id()
        self._validate_title()
        self._validate_description()
        self._validate_priority()

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------

    def _validate_id(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Recommendation.id must be a non-empty string.")

    def _validate_assessment_id(self) -> None:
        if not isinstance(self.assessment_id, str) or not self.assessment_id.strip():
            raise ValueError(
                "Recommendation.assessment_id must be a non-empty string."
            )

    def _validate_title(self) -> None:
        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("Recommendation.title must be a non-empty string.")
        if len(self.title.strip()) > 200:
            raise ValueError(
                "Recommendation.title must not exceed 200 characters."
            )

    def _validate_description(self) -> None:
        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError(
                "Recommendation.description must be a non-empty string."
            )
        if len(self.description.strip()) > 5000:
            raise ValueError(
                "Recommendation.description must not exceed 5000 characters."
            )

    def _validate_priority(self) -> None:
        if not isinstance(self.priority, RecommendationPriority):
            raise ValueError(
                f"Recommendation.priority must be a RecommendationPriority enum member. "
                f"Received: {self.priority!r}"
            )

    # ------------------------------------------------------------------
    # Domain behaviour
    # ------------------------------------------------------------------

    def is_urgent(self) -> bool:
        """Return True if this recommendation requires immediate attention."""
        return self.priority == RecommendationPriority.HIGH

    def to_dict(self) -> dict:
        """Serialise to a plain dictionary."""
        return {
            "id": self.id,
            "assessment_id": self.assessment_id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.value,
        }

    def __repr__(self) -> str:
        return (
            f"Recommendation(id={self.id!r}, assessment_id={self.assessment_id!r}, "
            f"priority={self.priority.value!r}, title={self.title!r})"
        )
