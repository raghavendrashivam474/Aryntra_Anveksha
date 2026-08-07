"""
backend/schemas/recommendation.py
-----------------------------------
Pydantic schema for the Recommendation domain entity.
"""

from __future__ import annotations

from pydantic import BaseModel

from backend.domain.enums import RecommendationPriority


class RecommendationSchema(BaseModel):
    """Output schema representing a clinical recommendation."""

    id: str
    assessment_id: str
    title: str
    description: str
    priority: RecommendationPriority

    model_config = {"from_attributes": True}
