"""
backend/decision_engine/merger.py

Merge deterministic and AI recommendations into a final ordered list.

Rules:
- AI recommendations appear first when available.
- Deterministic recommendations fill remaining slots.
- If AI failed, only deterministic recommendations are returned.
- Duplicates (case-insensitive) are suppressed.
"""

from __future__ import annotations

import logging
from typing import List, Optional

from backend.domain.ai_assessment import EnhancedRecommendation

logger = logging.getLogger(__name__)


def merge_recommendations(
    deterministic_recommendations: List[str],
    ai_result,                          # AIAnalysisResult | None
    max_total: int = 6,
) -> List[EnhancedRecommendation]:
    """
    Produce a merged, deduplicated recommendation list.

    Args:
        deterministic_recommendations: Static recommendations from the rule engine.
        ai_result:                     AIAnalysisResult (may be None or failed).
        max_total:                     Maximum number of recommendations to return.

    Returns:
        List of EnhancedRecommendation objects ordered by source priority.
    """
    merged: List[EnhancedRecommendation] = []
    seen: set = set()

    def add(text: str, source: str, priority: int) -> None:
        normalised = text.strip().lower()
        if normalised in seen:
            return
        seen.add(normalised)
        merged.append(
            EnhancedRecommendation(
                text=text.strip(), source=source, priority=priority
            )
        )

    # AI recommendations first (higher specificity)
    if ai_result and ai_result.success and ai_result.recommendations:
        for i, rec in enumerate(ai_result.recommendations):
            add(rec, source="ai", priority=i)
        logger.debug(
            "Added %d AI recommendations", len(ai_result.recommendations)
        )

    # Deterministic recommendations fill remaining slots
    det_priority_start = len(merged)
    for i, rec in enumerate(deterministic_recommendations):
        add(rec, source="deterministic", priority=det_priority_start + i)

    result = merged[:max_total]

    logger.info(
        "Final recommendation list: %d items (%d AI, %d deterministic)",
        len(result),
        sum(1 for r in result if r.source == "ai"),
        sum(1 for r in result if r.source == "deterministic"),
    )

    return result
