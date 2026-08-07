"""
backend/domain/ai_assessment.py

AI-specific domain objects (BT-104).

These extend the domain layer without modifying existing entities.
Patient, ScreeningSession, RiskAssessment, and Recommendation
are all unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class AIAssessmentResult:
    """
    AI augmentation of a deterministic risk assessment.

    Attached to the combined result returned by the API.
    The deterministic assessment remains the source of truth.
    """

    ai_summary: str
    ai_confidence: float
    ai_reasoning: str
    ai_observations: List[str] = field(default_factory=list)
    ai_provider: str = "unknown"
    ai_model: str = "unknown"
    available: bool = True

    @classmethod
    def unavailable(cls) -> "AIAssessmentResult":
        """Return a placeholder used when AI analysis was not performed."""
        return cls(
            ai_summary="AI analysis not available.",
            ai_confidence=0.0,
            ai_reasoning=(
                "AI provider was unavailable or analysis failed. "
                "Deterministic results are shown."
            ),
            ai_observations=[],
            ai_provider="none",
            ai_model="none",
            available=False,
        )


@dataclass
class EnhancedRecommendation:
    """
    A recommendation that may originate from AI or the deterministic engine.

    Both sources are supported in a single unified list.
    """

    text: str
    source: str      # "ai" | "deterministic"
    priority: int = 0

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "source": self.source,
            "priority": self.priority,
        }


@dataclass
class CombinedScreeningResult:
    """
    Complete result returned by the completion endpoint.

    Merges deterministic assessment, AI assessment, and the final
    recommendation list into a single API-ready structure.
    """

    deterministic_score: float
    deterministic_risk_level: str
    ai_assessment: AIAssessmentResult
    recommendations: List[EnhancedRecommendation] = field(default_factory=list)
    screening_id: str = ""
    patient_id: str = ""

    @property
    def ai_enhanced(self) -> bool:
        """True if AI analysis was successfully performed."""
        return self.ai_assessment.available
