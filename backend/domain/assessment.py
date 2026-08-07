"""
backend/domain/assessment.py
-----------------------------
Risk Assessment domain entity and deterministic scoring engine.

Responsibilities:
    - Represent the output of a completed screening session
    - Apply deterministic threshold-based risk classification
    - Provide a stable interface that the AI engine (BT-104) will augment

Risk thresholds (placeholder — clinical team will refine):
    LOW     :  0.0 – 25.0
    MEDIUM  : 25.1 – 60.0
    HIGH    : 60.1+

These thresholds are defined as class-level constants and are the
single source of truth. Tests assert against these constants directly
so that a threshold change propagates automatically.

This is a pure Python dataclass. No ORM, no AI, no database I/O.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from backend.domain.enums import RiskLevel


def _utc_now() -> datetime:
    """Return current UTC datetime. Isolated for testability."""
    return datetime.now(tz=timezone.utc)


# ---------------------------------------------------------------------------
# Threshold constants
# ---------------------------------------------------------------------------

RISK_THRESHOLD_LOW_MAX: float = 25.0
RISK_THRESHOLD_MEDIUM_MAX: float = 60.0


def classify_risk(total_score: float) -> RiskLevel:
    """
    Map a numeric total score to a deterministic RiskLevel.

    This function is the single source of truth for risk classification.
    The AI engine (BT-104) may call this as a baseline and then adjust.

    Args:
        total_score: Non-negative aggregate score from the scoring engine.

    Returns:
        RiskLevel.LOW    for scores 0.0 – 25.0
        RiskLevel.MEDIUM for scores 25.1 – 60.0
        RiskLevel.HIGH   for scores 60.1+

    Raises:
        ValueError: If total_score is negative or not numeric.

    Example:
        classify_risk(10.0)  -> RiskLevel.LOW
        classify_risk(45.0)  -> RiskLevel.MEDIUM
        classify_risk(75.0)  -> RiskLevel.HIGH
    """
    if isinstance(total_score, bool):
        raise ValueError("total_score must be a numeric value.")
    if not isinstance(total_score, (int, float)):
        raise ValueError(
            f"total_score must be a numeric value. Received: {type(total_score).__name__}"
        )
    if total_score < 0:
        raise ValueError(
            f"total_score must be non-negative. Received: {total_score}"
        )

    if total_score <= RISK_THRESHOLD_LOW_MAX:
        return RiskLevel.LOW
    if total_score <= RISK_THRESHOLD_MEDIUM_MAX:
        return RiskLevel.MEDIUM
    return RiskLevel.HIGH


@dataclass
class RiskAssessment:
    """
    The deterministic output of a completed screening session.

    Produced once per session after all responses have been scored.
    The AI engine (BT-104) will read this entity and may augment
    the risk_level or add explanatory narrative.

    Attributes:
        id:           Unique assessment identifier.
        session_id:   Foreign key to ScreeningSession.id.
        total_score:  Sum of all response scores. Must be >= 0.
        risk_level:   Deterministic classification based on total_score.
        generated_at: UTC timestamp when the assessment was produced.

    Example:
        assessment = RiskAssessment.create(
            id="asmnt_001",
            session_id="ses_001",
            total_score=45.0,
        )
        # risk_level is automatically classified as MEDIUM
    """

    id: str
    session_id: str
    total_score: float
    risk_level: RiskLevel
    generated_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        self._validate_id()
        self._validate_session_id()
        self._validate_total_score()
        self._validate_risk_level()

    # ------------------------------------------------------------------
    # Factory method
    # ------------------------------------------------------------------

    @classmethod
    def create(
        cls,
        id: str,
        session_id: str,
        total_score: float,
    ) -> "RiskAssessment":
        """
        Construct a RiskAssessment with automatically classified risk_level.

        Prefer this factory method over direct construction to ensure
        total_score and risk_level are always consistent.

        Args:
            id:          Unique assessment identifier.
            session_id:  The session this assessment belongs to.
            total_score: Non-negative aggregate score.

        Returns:
            RiskAssessment with risk_level populated by classify_risk().

        Raises:
            ValueError: If total_score is invalid.
        """
        risk_level = classify_risk(total_score)
        return cls(
            id=id,
            session_id=session_id,
            total_score=total_score,
            risk_level=risk_level,
        )

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------

    def _validate_id(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("RiskAssessment.id must be a non-empty string.")

    def _validate_session_id(self) -> None:
        if not isinstance(self.session_id, str) or not self.session_id.strip():
            raise ValueError(
                "RiskAssessment.session_id must be a non-empty string."
            )

    def _validate_total_score(self) -> None:
        if isinstance(self.total_score, bool):
            raise ValueError("RiskAssessment.total_score must be a numeric value.")
        if not isinstance(self.total_score, (int, float)):
            raise ValueError("RiskAssessment.total_score must be a numeric value.")
        if self.total_score < 0:
            raise ValueError(
                f"RiskAssessment.total_score must be >= 0. "
                f"Received: {self.total_score}"
            )

    def _validate_risk_level(self) -> None:
        if not isinstance(self.risk_level, RiskLevel):
            raise ValueError(
                f"RiskAssessment.risk_level must be a RiskLevel enum member. "
                f"Received: {self.risk_level!r}"
            )

    # ------------------------------------------------------------------
    # Domain behaviour
    # ------------------------------------------------------------------

    def is_high_risk(self) -> bool:
        """Return True if this assessment classified the patient as HIGH risk."""
        return self.risk_level == RiskLevel.HIGH

    def is_low_risk(self) -> bool:
        """Return True if this assessment classified the patient as LOW risk."""
        return self.risk_level == RiskLevel.LOW

    def to_dict(self) -> dict:
        """Serialise to a plain dictionary with ISO 8601 timestamp."""
        return {
            "id": self.id,
            "session_id": self.session_id,
            "total_score": self.total_score,
            "risk_level": self.risk_level.value,
            "generated_at": self.generated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return (
            f"RiskAssessment(id={self.id!r}, session_id={self.session_id!r}, "
            f"total_score={self.total_score}, risk_level={self.risk_level.value!r})"
        )
