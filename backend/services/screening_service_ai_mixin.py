"""
backend/services/screening_service_ai_mixin.py

AI augmentation integration point for ScreeningService.

build_combined_result() is called from complete_screening()
after the deterministic classification step.

If AI analysis fails, deterministic results are used as fallback.
The screening never fails due to AI issues.

M7 changes:
    - Populates AIHealthInsights from structured AIAnalysisResult fields.
    - Passes insights into CombinedScreeningResult.
    - Passes prompt_version and generated_at into AIAssessmentResult.
"""

from __future__ import annotations

import logging
from typing import List, Optional

from backend.decision_engine.merger import merge_recommendations
from backend.decision_engine.prompts import ResponseContext
from backend.domain.ai_assessment import (
    AIAssessmentResult,
    CombinedScreeningResult,
)
from backend.domain.ai_insights import AIHealthInsights
from backend.services.ai_service import AIAnalysisResult, AIService

logger = logging.getLogger(__name__)


def build_combined_result(
    screening_id: str,
    patient_id: str,
    deterministic_score: float,
    deterministic_risk_level: str,
    deterministic_recommendations: List[str],
    response_contexts: List[ResponseContext],
    patient_age: Optional[int] = None,
    patient_gender: Optional[str] = None,
    medical_history: Optional[str] = None,
    max_possible_score: Optional[float] = None,
    ai_service: Optional[AIService] = None,
) -> CombinedScreeningResult:
    """
    Run AI analysis and merge with deterministic results.

    Args:
        screening_id:                  Screening being completed.
        patient_id:                    Patient being screened.
        deterministic_score:           Score from the rule engine.
        deterministic_risk_level:      Risk level string from the rule engine.
        deterministic_recommendations: Static recommendation texts.
        response_contexts:             Prepared ResponseContext list.
        patient_age:                   Optional patient age.
        patient_gender:                Optional patient gender.
        medical_history:               Optional medical history.
        max_possible_score:            Optional maximum possible score.
        ai_service:                    Injected service (test support).

    Returns:
        CombinedScreeningResult ready for API serialisation.
    """
    service = ai_service or AIService()

    # Run AI analysis
    ai_result: AIAnalysisResult = service.analyse_screening(
        screening_id=screening_id,
        patient_id=patient_id,
        responses=response_contexts,
        deterministic_score=deterministic_score,
        deterministic_risk_level=deterministic_risk_level,
        patient_age=patient_age,
        patient_gender=patient_gender,
        medical_history=medical_history,
        max_possible_score=max_possible_score,
    )

    # Build AI assessment domain object and structured insights
    if ai_result.success:
        ai_assessment = AIAssessmentResult(
            ai_summary=ai_result.explanation,
            ai_confidence=ai_result.confidence,
            ai_reasoning=ai_result.reasoning,
            ai_observations=ai_result.observations,
            ai_provider=ai_result.provider,
            ai_model=ai_result.model,
            available=True,
            prompt_version=ai_result.prompt_version,
            generated_at=ai_result.generated_at,
        )
        insights = AIHealthInsights(
            summary=ai_result.summary or ai_result.explanation,
            key_findings=ai_result.key_findings,
            risk_factors=ai_result.risk_factors,
            protective_factors=ai_result.protective_factors,
            lifestyle_insights=ai_result.lifestyle_insights,
            follow_up_suggestions=ai_result.follow_up_suggestions,
        )
    else:
        logger.warning(
            "AI analysis failed for screening %s: %s — using fallback",
            screening_id,
            ai_result.error,
        )
        ai_assessment = AIAssessmentResult.unavailable()
        insights = AIHealthInsights.unavailable()

    # Merge recommendations
    recommendations = merge_recommendations(
        deterministic_recommendations=deterministic_recommendations,
        ai_result=ai_result if ai_result.success else None,
    )

    return CombinedScreeningResult(
        screening_id=screening_id,
        patient_id=patient_id,
        deterministic_score=deterministic_score,
        deterministic_risk_level=deterministic_risk_level,
        ai_assessment=ai_assessment,
        recommendations=recommendations,
        insights=insights,
    )
