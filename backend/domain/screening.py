"""
backend/domain/screening.py
----------------------------
Screening Session domain entity.

Represents one complete health screening attempt by a patient.

Responsibilities:
    - Connect a patient to their responses and assessment
    - Track the session lifecycle (in_progress → completed/abandoned)
    - Store aggregate scoring output once the session is complete

This is a pure Python dataclass. No ORM, no database I/O.

Session lifecycle:
    1. Session is created with status=IN_PROGRESS
    2. Patient answers questions (PatientResponse records created separately)
    3. Session is marked complete via complete(), which sets:
         - completed_at
         - overall_score
         - risk_level
         - status = COMPLETED
    4. Alternatively abandoned via abandon()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

from backend.domain.enums import RiskLevel, SessionStatus


def _utc_now() -> datetime:
    """Return the current UTC datetime. Isolated for testability."""
    return datetime.now(tz=timezone.utc)


@dataclass
class ScreeningSession:
    """
    One screening attempt by one patient.

    Attributes:
        id:            Unique session identifier.
        patient_id:    Foreign key to Patient.id.
        started_at:    UTC timestamp when the session began.
        completed_at:  UTC timestamp when the session ended. None if in progress.
        status:        Current lifecycle state.
        overall_score: Aggregate numeric score. None until session is completed.
        risk_level:    Risk classification. None until session is completed.

    Example:
        session = ScreeningSession(
            id="ses_001",
            patient_id="pat_001",
        )
        session.complete(overall_score=45.0, risk_level=RiskLevel.MEDIUM)
    """

    id: str
    patient_id: str
    started_at: datetime = field(default_factory=_utc_now)
    completed_at: Optional[datetime] = None
    status: SessionStatus = SessionStatus.IN_PROGRESS
    overall_score: Optional[float] = None
    risk_level: Optional[RiskLevel] = None

    def __post_init__(self) -> None:
        self._validate_id()
        self._validate_patient_id()
        self._validate_status()
        self._validate_overall_score()

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------

    def _validate_id(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("ScreeningSession.id must be a non-empty string.")

    def _validate_patient_id(self) -> None:
        if not isinstance(self.patient_id, str) or not self.patient_id.strip():
            raise ValueError(
                "ScreeningSession.patient_id must be a non-empty string."
            )

    def _validate_status(self) -> None:
        if not isinstance(self.status, SessionStatus):
            raise ValueError(
                f"ScreeningSession.status must be a SessionStatus enum member. "
                f"Received: {self.status!r}"
            )

    def _validate_overall_score(self) -> None:
        if self.overall_score is None:
            return
        if not isinstance(self.overall_score, (int, float)) or isinstance(
            self.overall_score, bool
        ):
            raise ValueError(
                "ScreeningSession.overall_score must be a numeric value."
            )
        if self.overall_score < 0:
            raise ValueError(
                "ScreeningSession.overall_score must be non-negative. "
                f"Received: {self.overall_score}"
            )

    # ------------------------------------------------------------------
    # Domain behaviour
    # ------------------------------------------------------------------

    def complete(self, overall_score: float, risk_level: RiskLevel) -> None:
        """
        Mark the session as completed.

        Sets completed_at, overall_score, risk_level, and transitions
        status to COMPLETED.

        Args:
            overall_score: Final aggregate score (non-negative).
            risk_level:    Computed risk classification.

        Raises:
            ValueError: If the session is not IN_PROGRESS.
            ValueError: If overall_score is negative.
            ValueError: If risk_level is not a RiskLevel enum member.
        """
        if self.status != SessionStatus.IN_PROGRESS:
            raise ValueError(
                f"Cannot complete a session that is not IN_PROGRESS. "
                f"Current status: {self.status.value!r}"
            )
        if not isinstance(overall_score, (int, float)) or isinstance(
            overall_score, bool
        ):
            raise ValueError("overall_score must be a numeric value.")
        if overall_score < 0:
            raise ValueError(
                f"overall_score must be non-negative. Received: {overall_score}"
            )
        if not isinstance(risk_level, RiskLevel):
            raise ValueError(
                f"risk_level must be a RiskLevel enum member. "
                f"Received: {risk_level!r}"
            )

        self.overall_score = overall_score
        self.risk_level = risk_level
        self.completed_at = _utc_now()
        self.status = SessionStatus.COMPLETED

    def abandon(self) -> None:
        """
        Mark the session as abandoned.

        Raises:
            ValueError: If the session is not IN_PROGRESS.
        """
        if self.status != SessionStatus.IN_PROGRESS:
            raise ValueError(
                f"Cannot abandon a session that is not IN_PROGRESS. "
                f"Current status: {self.status.value!r}"
            )
        self.status = SessionStatus.ABANDONED
        self.completed_at = _utc_now()

    def is_complete(self) -> bool:
        """Return True if the session has been completed."""
        return self.status == SessionStatus.COMPLETED

    def is_in_progress(self) -> bool:
        """Return True if the session is still active."""
        return self.status == SessionStatus.IN_PROGRESS

    def duration_seconds(self) -> Optional[float]:
        """
        Return the session duration in seconds.

        Returns None if the session has not been completed or abandoned.
        """
        if self.completed_at is None:
            return None
        return (self.completed_at - self.started_at).total_seconds()

    def to_dict(self) -> dict:
        """Serialise to a plain dictionary with ISO 8601 timestamps."""
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "started_at": self.started_at.isoformat(),
            "completed_at": (
                self.completed_at.isoformat() if self.completed_at else None
            ),
            "status": self.status.value,
            "overall_score": self.overall_score,
            "risk_level": self.risk_level.value if self.risk_level else None,
        }

    def __repr__(self) -> str:
        return (
            f"ScreeningSession(id={self.id!r}, patient_id={self.patient_id!r}, "
            f"status={self.status.value!r})"
        )
