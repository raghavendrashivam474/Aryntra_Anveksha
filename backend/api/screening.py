"""
backend/api/screening.py

Screening API endpoints.

M7 change:
    complete_screening() reads the combined_result from the service dict
    and returns EnhancedCompletionResponse — structured deterministic
    assessment, AI health insights, and merged recommendations.

    The endpoint also preserves the legacy session/assessment fields
    so existing integration tests that check result["session"] and
    result["assessment"] continue to work.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database.session import get_db
from backend.schemas.ai_assessment import (
    AIAssessmentSchema,
    AIHealthInsightsSchema,
    DeterministicAssessmentSchema,
    EnhancedCompletionResponse,
    EnhancedRecommendationSchema,
)
from backend.schemas.assessment import RiskAssessmentSchema
from backend.schemas.recommendation import RecommendationSchema
from backend.schemas.screening import (
    ScreeningSessionCreateSchema,
    ScreeningSessionSchema,
)
from backend.services.screening_service import ScreeningService
from backend.core.exceptions import ResourceNotFoundError

router = APIRouter(prefix="/screenings", tags=["screenings"])


@router.post(
    "",
    response_model=ScreeningSessionSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_screening(
    payload: ScreeningSessionCreateSchema,
    db: Session = Depends(get_db),
):
    service = ScreeningService(db)
    try:
        session = service.create_screening(patient_id=payload.patient_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=exc.message
        )
    return ScreeningSessionSchema.model_validate(session.to_dict())


@router.get("/{session_id}", response_model=ScreeningSessionSchema)
def get_screening(session_id: str, db: Session = Depends(get_db)):
    service = ScreeningService(db)
    try:
        session = service.get_screening(session_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=exc.message
        )
    return ScreeningSessionSchema.model_validate(session.to_dict())


@router.post("/{session_id}/complete")
def complete_screening(session_id: str, db: Session = Depends(get_db)):
    """
    Complete a screening session.

    Returns a response containing:
        session                 — session status and metadata
        assessment              — deterministic risk assessment
        recommendations         — deterministic recommendation list
        deterministic_assessment — structured deterministic summary (M7)
        ai_assessment           — AI metadata and legacy summary (M7)
        insights                — structured AI health insights (M7)
        ai_enhanced             — True if AI analysis succeeded (M7)

    AI failure never causes this endpoint to fail.
    The deterministic assessment is always present.
    """
    service = ScreeningService(db)
    try:
        result = service.complete_screening(session_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=exc.message
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        )

    combined = result["combined_result"]
    ai       = combined.ai_assessment
    ins      = combined.insights

    # Serialise legacy fields (backward compat with existing tests)
    session_schema = ScreeningSessionSchema.model_validate(
        result["session"].to_dict()
    ).model_dump()

    assessment_schema = RiskAssessmentSchema.model_validate(
        result["assessment"].to_dict()
    ).model_dump()

    legacy_recommendations = [
        RecommendationSchema.model_validate(r.to_dict()).model_dump()
        for r in result["recommendations"]
    ]

    return {
        # Legacy keys — existing tests rely on these
        "session":         session_schema,
        "assessment":      assessment_schema,
        "recommendations": legacy_recommendations,

        # M7 structured keys
        "deterministic_assessment": DeterministicAssessmentSchema(
            risk_level=combined.deterministic_risk_level,
            score=combined.deterministic_score,
        ).model_dump(),

        "ai_assessment": AIAssessmentSchema(
            available=ai.available,
            ai_summary=ai.ai_summary,
            ai_confidence=ai.ai_confidence,
            ai_reasoning=ai.ai_reasoning,
            ai_observations=ai.ai_observations,
            ai_provider=ai.ai_provider,
            ai_model=ai.ai_model,
            prompt_version=ai.prompt_version,
            generated_at=ai.generated_at,
        ).model_dump(),

        "insights": AIHealthInsightsSchema(
            summary=ins.summary,
            key_findings=ins.key_findings,
            risk_factors=ins.risk_factors,
            protective_factors=ins.protective_factors,
            lifestyle_insights=ins.lifestyle_insights,
            follow_up_suggestions=ins.follow_up_suggestions,
        ).model_dump(),

        "ai_enhanced": combined.ai_enhanced,
    }


@router.get(
    "/{session_id}/results",
    summary="Get completed screening results",
    description=(
        "Read-only retrieval of a completed screening result. "
        "Returns deterministic assessment and recommendations from the database. "
        "Does not trigger scoring or AI inference. "
        "AI insights are not returned here — they exist in the frontend "
        "cache from the original completion call."
    ),
)
def get_screening_results(session_id: str, db: Session = Depends(get_db)):
    """
    Retrieve the persisted result of a completed screening.

    This is a pure read operation. It does not:
    - Re-run the deterministic engine
    - Re-invoke the AI layer
    - Modify any session state

    Returns 404 if the session does not exist or is not completed.
    """
    service = ScreeningService(db)
    result = service.get_screening_results(session_id)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Screening result not found or not yet completed",
        )

    return result
