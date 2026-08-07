"""
backend/schemas/ai_assessment.py

Pydantic schemas for AI-enhanced API responses (BT-104).

These extend the existing completion response without breaking
backward compatibility. All existing fields remain unchanged.
New fields are additive.
"""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class AIAssessmentSchema(BaseModel):
    """AI augmentation of the deterministic risk assessment."""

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
    Enhanced response from POST /screenings/{id}/complete.

    Backward-compatible: all original fields remain.
    AI fields are additive.
    """

    screening_id: str
    patient_id: str

    # Deterministic — unchanged source of truth
    deterministic_assessment: DeterministicAssessmentSchema

    # AI augmentation
    ai_assessment: AIAssessmentSchema

    # Merged recommendations
    recommendations: List[EnhancedRecommendationSchema]

    # Convenience flag
    ai_enhanced: bool = Field(
        description="True if AI analysis was successfully performed"
    )
