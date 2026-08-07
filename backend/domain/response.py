"""
backend/domain/response.py
---------------------------
Patient Response domain entity.

Represents one patient answer to one screening question.

Responsibilities:
    - Store the raw answer as submitted by the patient
    - Store the computed numeric score for that answer
    - Link back to the session and the question

Score computation is performed by the scoring engine (BT-103).
This entity only stores the result — it does not compute it.
No AI evaluation occurs here.

This is a pure Python dataclass. No ORM, no database I/O.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class PatientResponse:
    """
    One answer given by a patient to one screening question.

    Attributes:
        id:          Unique response identifier.
        session_id:  Foreign key to ScreeningSession.id.
        question_id: Foreign key to ScreeningQuestion.id.
        answer:      Raw answer string as submitted. Must be non-empty.
        score:       Numeric score computed for this answer.
                     None until scoring is applied.
                     Must be >= 0 when set.

    Example:
        response = PatientResponse(
            id="resp_001",
            session_id="ses_001",
            question_id="q_001",
            answer="yes",
            score=10.0,
        )
    """

    id: str
    session_id: str
    question_id: str
    answer: str
    score: Optional[float] = None

    def __post_init__(self) -> None:
        self._validate_id()
        self._validate_session_id()
        self._validate_question_id()
        self._validate_answer()
        self._validate_score()

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------

    def _validate_id(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("PatientResponse.id must be a non-empty string.")

    def _validate_session_id(self) -> None:
        if not isinstance(self.session_id, str) or not self.session_id.strip():
            raise ValueError(
                "PatientResponse.session_id must be a non-empty string."
            )

    def _validate_question_id(self) -> None:
        if not isinstance(self.question_id, str) or not self.question_id.strip():
            raise ValueError(
                "PatientResponse.question_id must be a non-empty string."
            )

    def _validate_answer(self) -> None:
        if not isinstance(self.answer, str) or not self.answer.strip():
            raise ValueError(
                "PatientResponse.answer must be a non-empty string."
            )

    def _validate_score(self) -> None:
        if self.score is None:
            return
        if isinstance(self.score, bool):
            raise ValueError("PatientResponse.score must be a numeric value.")
        if not isinstance(self.score, (int, float)):
            raise ValueError("PatientResponse.score must be a numeric value.")
        if self.score < 0:
            raise ValueError(
                f"PatientResponse.score must be >= 0. Received: {self.score}"
            )

    # ------------------------------------------------------------------
    # Domain behaviour
    # ------------------------------------------------------------------

    def apply_score(self, score: float) -> None:
        """
        Assign a computed score to this response.

        Args:
            score: Non-negative numeric score.

        Raises:
            ValueError: If score is negative or not numeric.
        """
        if isinstance(score, bool):
            raise ValueError("score must be a numeric value.")
        if not isinstance(score, (int, float)):
            raise ValueError("score must be a numeric value.")
        if score < 0:
            raise ValueError(
                f"score must be >= 0. Received: {score}"
            )
        self.score = score

    def is_scored(self) -> bool:
        """Return True if a score has been applied to this response."""
        return self.score is not None

    def to_dict(self) -> dict:
        """Serialise to a plain dictionary."""
        return {
            "id": self.id,
            "session_id": self.session_id,
            "question_id": self.question_id,
            "answer": self.answer,
            "score": self.score,
        }

    def __repr__(self) -> str:
        return (
            f"PatientResponse(id={self.id!r}, session_id={self.session_id!r}, "
            f"question_id={self.question_id!r}, score={self.score})"
        )
