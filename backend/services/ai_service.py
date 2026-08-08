"""
backend/services/ai_service.py

AI Analysis Service.

Orchestrates the full AI augmentation pipeline:
    Input context -> Prompt -> Provider -> LLM -> Parsed response -> Result

The service is the single point of contact for AI functionality.
All other layers interact with this service, not with providers directly.

Fallback behaviour:
    If AI analysis fails for any reason, returns AIAnalysisResult with
    success=False. The caller falls back to deterministic results.
    The screening never fails due to AI unavailability.

M7 additions:
    - AIAnalysisResult carries structured insight fields.
    - AIAnalysisResult carries prompt_version and generated_at metadata.
    - analyse_screening() populates all M7 fields from ParsedAIAssessment.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional

from backend.decision_engine.parser import AIResponseParseError, parse_ai_response
from backend.decision_engine.prompts import (
    PROMPT_VERSION,
    PatientContext,
    ResponseContext,
    ScreeningContext,
    build_screening_prompt,
)
from backend.decision_engine.providers.base import AIProviderError, BaseAIProvider
from backend.decision_engine.providers.factory import create_provider

logger = logging.getLogger(__name__)


def _utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


# ---------------------------------------------------------------------------
# Typed result
# ---------------------------------------------------------------------------


@dataclass
class AIAnalysisResult:
    """
    Structured AI analysis returned to callers.

    Typed boundary between the AI layer and the domain layer.

    M7 additions:
        summary, key_findings, risk_factors, protective_factors,
        lifestyle_insights, follow_up_suggestions — structured insight fields.
        prompt_version — identifies the prompt that produced this result.
        generated_at   — UTC timestamp of analysis.
    """

    explanation: str
    observations: List[str]
    recommendations: List[str]
    confidence: float
    reasoning: str
    provider: str
    model: str
    success: bool = True
    error: Optional[str] = None
    warnings: List[str] = field(default_factory=list)

    # M7 structured insight fields
    summary: str = ""
    key_findings: List[str] = field(default_factory=list)
    risk_factors: List[str] = field(default_factory=list)
    protective_factors: List[str] = field(default_factory=list)
    lifestyle_insights: List[str] = field(default_factory=list)
    follow_up_suggestions: List[str] = field(default_factory=list)

    # M7 metadata
    prompt_version: str = PROMPT_VERSION
    generated_at: datetime = field(default_factory=_utc_now)


def _failed_result(reason: str) -> AIAnalysisResult:
    """Return a failure result that signals callers to use fallback."""
    return AIAnalysisResult(
        explanation="",
        observations=[],
        recommendations=[],
        confidence=0.0,
        reasoning="",
        provider="none",
        model="none",
        success=False,
        error=reason,
        prompt_version=PROMPT_VERSION,
        generated_at=_utc_now(),
    )


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------


class AIService:
    """
    AI Analysis Service.

    Typical usage:
        service = AIService()
        result  = service.analyse_screening(...)

        if result.success:
            # use AI results
        else:
            # fall back to deterministic results
    """

    def __init__(self, provider: Optional[BaseAIProvider] = None) -> None:
        """
        Args:
            provider: Inject a specific provider (test support).
                      If None, the factory creates one from configuration.
        """
        self._provider = provider

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def analyse_screening(
        self,
        screening_id: str,
        patient_id: str,
        responses: List[ResponseContext],
        deterministic_score: float,
        deterministic_risk_level: str,
        patient_age: Optional[int] = None,
        patient_gender: Optional[str] = None,
        medical_history: Optional[str] = None,
        max_possible_score: Optional[float] = None,
    ) -> AIAnalysisResult:
        """
        Run AI analysis on a completed screening.

        Always returns an AIAnalysisResult — never raises.
        Failures are encoded in result.success=False.
        """
        logger.info(
            "Starting AI analysis for screening %s (risk=%s, score=%.1f)",
            screening_id,
            deterministic_risk_level,
            deterministic_score,
        )

        # 1. Build context
        context = ScreeningContext(
            screening_id=screening_id,
            patient=PatientContext(
                patient_id=patient_id,
                age=patient_age,
                gender=patient_gender,
                medical_history=medical_history,
            ),
            responses=responses,
            deterministic_score=deterministic_score,
            deterministic_risk_level=deterministic_risk_level,
            max_possible_score=max_possible_score,
        )

        # 2. Build prompt
        try:
            prompt = build_screening_prompt(context)
        except Exception as exc:
            logger.error("Prompt construction failed: %s", exc)
            return _failed_result(f"Prompt construction failed: {exc}")

        # 3. Get provider
        try:
            provider = self._get_provider()
        except Exception as exc:
            logger.error("Provider creation failed: %s", exc)
            return _failed_result(f"Provider unavailable: {exc}")

        # 4. Execute prompt
        try:
            provider_response = provider.complete(prompt)
        except AIProviderError as exc:
            logger.warning(
                "AI provider error for screening %s: %s", screening_id, exc
            )
            return _failed_result(f"AI provider error: {exc}")

        # 5. Parse response
        try:
            parsed = parse_ai_response(provider_response.raw_text)
        except AIResponseParseError as exc:
            logger.warning(
                "AI response parse error for screening %s: %s",
                screening_id, exc
            )
            return _failed_result(f"Response parse error: {exc}")

        # 6. Build result — legacy fields + M7 structured fields
        result = AIAnalysisResult(
            explanation=parsed.explanation,
            observations=parsed.observations,
            recommendations=parsed.recommendations,
            confidence=parsed.confidence,
            reasoning=parsed.reasoning,
            provider=provider_response.provider,
            model=provider_response.model,
            success=True,
            warnings=parsed.parse_warnings,
            # M7 structured insight fields
            summary=parsed.summary,
            key_findings=parsed.key_findings,
            risk_factors=parsed.risk_factors,
            protective_factors=parsed.protective_factors,
            lifestyle_insights=parsed.lifestyle_insights,
            follow_up_suggestions=parsed.follow_up_suggestions,
            # M7 metadata
            prompt_version=PROMPT_VERSION,
            generated_at=_utc_now(),
        )

        logger.info(
            "AI analysis complete for screening %s "
            "(confidence=%.2f, recommendations=%d, insights_populated=%s)",
            screening_id,
            result.confidence,
            len(result.recommendations),
            bool(result.key_findings or result.risk_factors),
        )

        return result

    def is_available(self) -> bool:
        """Return True if the AI provider is reachable."""
        try:
            provider = self._get_provider()
            return provider.health_check()
        except Exception:
            return False

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _get_provider(self) -> BaseAIProvider:
        if self._provider is not None:
            return self._provider
        return create_provider()
