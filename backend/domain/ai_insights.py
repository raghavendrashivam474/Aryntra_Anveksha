"""
backend/domain/ai_insights.py

Structured AI health insights domain object (M7).

Represents the structured, explainable output produced by the AI
augmentation layer. Distinct from AIAssessmentResult — that carries
metadata and the legacy summary fields. This carries the M7 structured
insight fields.

These are AI-generated interpretations, not deterministic clinical facts.
The deterministic assessment remains the source of truth.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class AIHealthInsights:
    """
    Structured health insights produced by AI analysis of a screening.

    All fields are AI-generated interpretations.
    None of these fields constitute a clinical diagnosis.

    Fields:
        summary:               Plain-language overview of the screening result.
        key_findings:          Specific observations drawn from patient responses.
        risk_factors:          Factors identified that elevate risk.
        protective_factors:    Factors identified that reduce or buffer risk.
        lifestyle_insights:    Observations about lifestyle patterns in responses.
        follow_up_suggestions: Non-prescriptive suggestions for next steps.
    """

    summary: str
    key_findings: List[str] = field(default_factory=list)
    risk_factors: List[str] = field(default_factory=list)
    protective_factors: List[str] = field(default_factory=list)
    lifestyle_insights: List[str] = field(default_factory=list)
    follow_up_suggestions: List[str] = field(default_factory=list)

    @classmethod
    def unavailable(cls) -> "AIHealthInsights":
        """
        Return a placeholder used when AI analysis was not performed
        or when the AI response could not be structured.
        """
        return cls(
            summary="AI health insights are not available for this screening.",
            key_findings=[],
            risk_factors=[],
            protective_factors=[],
            lifestyle_insights=[],
            follow_up_suggestions=[],
        )

    def is_populated(self) -> bool:
        """
        Return True if insights contain meaningful content beyond the summary.

        A populated insights object has at least one non-empty structured field.
        """
        return any([
            self.key_findings,
            self.risk_factors,
            self.protective_factors,
            self.lifestyle_insights,
            self.follow_up_suggestions,
        ])

    def to_dict(self) -> dict:
        """Serialise to a plain dictionary for API responses."""
        return {
            "summary": self.summary,
            "key_findings": self.key_findings,
            "risk_factors": self.risk_factors,
            "protective_factors": self.protective_factors,
            "lifestyle_insights": self.lifestyle_insights,
            "follow_up_suggestions": self.follow_up_suggestions,
        }
