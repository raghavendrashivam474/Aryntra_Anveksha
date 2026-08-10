"""
backend/schemas/ai_assessment.py

Pydantic schemas for AI-enhanced API responses (BT-104, M7).

M7 additions:
    - AIHealthInsightsSchema — structured insight fields.
    - AIAssessmentSchema gains: prompt_version, generated_at.
    - EnhancedCompletionResponse gains: insights field.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class AIHealthInsightsSchema(BaseModel):
    """
    Structured AI health insights (M7).

    All fields are AI-generated interpretations.
    None constitute a clinical diagnosis.
    """

    summary: str = Field(
        description="Plain-language overview of the screening result"
    )
    key_findings: List[str] = Field(
        default_factory=list,
        description="Specific observations drawn from patient responses",
    )
    risk_factors: List[str] = Field(
        default_factory=list,
        description="Factors identified that elevate risk",
    )
    protective_factors: List[str] = Field(
        default_factory=list,
        description="Factors identified that reduce or buffer risk",
    )
    lifestyle_insights: List[str] = Field(
        default_factory=list,
        description="Observations about lifestyle patterns in responses",
    )
    follow_up_suggestions: List[str] = Field(
        default_factory=list,
        description="Non-prescriptive suggestions for next steps",
    )

    model_config = {"from_attributes": True}


class AIAssessmentSchema(BaseModel):
    """
    AI augmentation of the deterministic risk assessment.

    M7 additions: prompt_version, generated_at.
    """

    available: bool = Field(
        description="False when AI provider was unavailable"
    )
    ai_summary: str = Field(
        description="Patient-friendly explanation of the risk level"
    )
    ai_confidence: float = Field(
        ge=0.0, le=1.0,
        description="AI confidence score between 0 and 1"
    )
    ai_reasoning: str = Field(
        description="Clinical reasoning connecting responses to risk level"
    )
    ai_observations: List[str] = Field(
        default_factory=list,
        description="Specific observations drawn from patient responses",
    )
    ai_provider: str
    ai_model: str
    prompt_version: str = Field(
        default="unknown",
        description="Prompt version that produced this assessment",
    )
    generated_at: Optional[datetime] = Field(
        default=None,
        description="UTC timestamp of AI analysis",
    )

    model_config = {"from_attributes": True}


class EnhancedRecommendationSchema(BaseModel):
    """A single recommendation with its source."""

    text: str
    source: str = Field(description="'ai' or 'deterministic'")
    priority: int

    model_config = {"from_attributes": True}


class DeterministicAssessmentSchema(BaseModel):
    """Deterministic assessment — source of truth, always present."""

    risk_level: str
    score: float
    max_score: Optional[float] = None


class EnhancedCompletionResponse(BaseModel):
    """
    Response from POST /screenings/{id}/complete.

    Structure:
        screening_id / patient_id       — identifiers
        deterministic_assessment        — always present, source of truth
        ai_assessment                   — metadata + legacy summary fields
        insights                        — M7 structured health insights
        recommendations                 — merged ordered list
        ai_enhanced                     — convenience flag
    """

    screening_id: str
    patient_id: str

    # Deterministic — unchanged source of truth
    deterministic_assessment: DeterministicAssessmentSchema

    # AI metadata + legacy summary
    ai_assessment: AIAssessmentSchema

    # M7 structured insights
    insights: AIHealthInsightsSchema

    # Merged recommendations
    recommendations: List[EnhancedRecommendationSchema]

    # Convenience flag
    ai_enhanced: bool = Field(
        description="True if AI analysis was successfully performed"
    )


# ---------------------------------------------------------------------------
# M9.3 — Read-only results response
# Returned by GET /screenings/{session_id}/results
# Contains only data that is persisted in the database.
# AI insights are NOT included here — they come from the completion
# response cache on the frontend.
# ---------------------------------------------------------------------------

class ScreeningResultResponse(BaseModel):
    """
    Read-only result for a completed screening.

    This is what GET /screenings/{id}/results returns.
    It contains only deterministic data persisted to the database.
    AI insights are ephemeral — they live in the frontend cache
    from the original completion call.

    The frontend treats ai_enhanced=False and ai_assessment.available=False
    when loading from this endpoint (cache miss / fresh load / refresh).
    """

    session_id: str
    patient_id: str
    completed_at: Optional[datetime] = None

    # Deterministic — always present, always from DB
    deterministic_assessment: DeterministicAssessmentSchema

    # Deterministic recommendations — always from DB
    recommendations: List[EnhancedRecommendationSchema]

    # AI fields — always absent on this endpoint
    # Frontend uses these defaults to render graceful state
    ai_assessment: AIAssessmentSchema = Field(
        default_factory=lambda: AIAssessmentSchema(
            available=False,
            ai_summary="AI insights are available immediately after screening completion.",
            ai_confidence=0.0,
            ai_reasoning="",
            ai_observations=[],
            ai_provider="none",
            ai_model="none",
            prompt_version="none",
            generated_at=None,
        )
    )
    insights: AIHealthInsightsSchema = Field(
        default_factory=lambda: AIHealthInsightsSchema(
            summary="Complete the screening to view AI health insights.",
            key_findings=[],
            risk_factors=[],
            protective_factors=[],
            lifestyle_insights=[],
            follow_up_suggestions=[],
        )
    )
    ai_enhanced: bool = False
