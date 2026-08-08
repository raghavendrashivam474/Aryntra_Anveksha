"""
backend/domain/ai_assessment.py

AI-specific domain objects (BT-104, M7).

These extend the domain layer without modifying existing entities.
Patient, ScreeningSession, RiskAssessment, and Recommendation
are all unchanged.

M7 additions:
    - AIAssessmentResult gains: prompt_version, generated_at
    - CombinedScreeningResult gains: insights (AIHealthInsights)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional

from backend.domain.ai_insights import AIHealthInsights


def _utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


@dataclass
class AIAssessmentResult:
    """
    AI augmentation of a deterministic risk assessment.

    Attached to the combined result returned by the API.
    The deterministic assessment remains the source of truth.

    M7 additions:
        prompt_version: Identifies which prompt definition produced this result.
        generated_at:   UTC timestamp of AI analysis.
    """

    ai_summary: str
    ai_confidence: float
    ai_reasoning: str
    ai_observations: List[str] = field(default_factory=list)
    ai_provider: str = "unknown"
    ai_model: str = "unknown"
    available: bool = True
    prompt_version: str = "unknown"
    generated_at: Optional[datetime] = field(default_factory=_utc_now)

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
            prompt_version="none",
            generated_at=_utc_now(),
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

    Merges deterministic assessment, AI assessment, structured AI
    health insights, and the final recommendation list into a single
    API-ready structure.

    M7 addition:
        insights: Structured AIHealthInsights object.
    """

    deterministic_score: float
    deterministic_risk_level: str
    ai_assessment: AIAssessmentResult
    recommendations: List[EnhancedRecommendation] = field(default_factory=list)
    screening_id: str = ""
    patient_id: str = ""
    insights: AIHealthInsights = field(default_factory=AIHealthInsights.unavailable)

    @property
    def ai_enhanced(self) -> bool:
        """True if AI analysis was successfully performed."""
        return self.ai_assessment.available
