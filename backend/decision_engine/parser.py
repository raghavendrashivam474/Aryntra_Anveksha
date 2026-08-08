"""
backend/decision_engine/parser.py

Parse and validate LLM output into typed domain objects.

The LLM is instructed to return JSON. This module extracts,
validates, and converts that JSON into structured results.
Malformed or incomplete responses are rejected with clear errors.

M7 changes:
    - ParsedAIAssessment gains structured insight fields:
      summary, key_findings, risk_factors, protective_factors,
      lifestyle_insights, follow_up_suggestions.
    - Safety validation applied to all insight fields via
      decision_engine.safety module.
    - All existing fields and tests remain unchanged.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from typing import List, Optional

from backend.decision_engine.safety import validate_ai_insights

logger = logging.getLogger(__name__)


@dataclass
class ParsedAIAssessment:
    """
    Validated, typed result extracted from an LLM response.

    All fields have safe defaults so partial responses can still be used.

    M7 additions:
        summary, key_findings, risk_factors, protective_factors,
        lifestyle_insights, follow_up_suggestions
    """

    explanation: str
    observations: List[str]
    recommendations: List[str]
    confidence: float
    reasoning: str
    raw_response: str
    parse_warnings: List[str] = field(default_factory=list)

    # M7 structured insight fields
    summary: str = ""
    key_findings: List[str] = field(default_factory=list)
    risk_factors: List[str] = field(default_factory=list)
    protective_factors: List[str] = field(default_factory=list)
    lifestyle_insights: List[str] = field(default_factory=list)
    follow_up_suggestions: List[str] = field(default_factory=list)


class AIResponseParseError(Exception):
    """Raised when the LLM response cannot be parsed into a usable structure."""


class AIResponseParser:
    """
    Transforms raw LLM text into a ParsedAIAssessment.

    Strategy:
        1. Extract JSON from the response (handles markdown fences).
        2. Validate required keys are present.
        3. Coerce types and apply defaults for optional/malformed values.
        4. Apply safety validation to all insight fields (M7).
        5. Return ParsedAIAssessment or raise AIResponseParseError.
    """

    _REQUIRED_KEYS = {"explanation", "recommendations"}
    _CONFIDENCE_DEFAULT = 0.5
    _MIN_RECOMMENDATIONS = 1
    _MAX_CONFIDENCE = 1.0
    _MIN_CONFIDENCE = 0.0

    def parse(self, raw_text: str) -> ParsedAIAssessment:
        """
        Parse LLM output into a ParsedAIAssessment.

        Args:
            raw_text: Raw string returned by the AI provider.

        Returns:
            ParsedAIAssessment with validated fields.

        Raises:
            AIResponseParseError: If the response is unusable.
        """
        warnings: List[str] = []

        json_text = self._extract_json(raw_text)
        data = self._parse_json(json_text)
        self._validate_required_keys(data)

        explanation = self._extract_string(
            data, "explanation", "No explanation provided.", warnings
        )
        observations = self._extract_string_list(
            data, "observations", warnings
        )
        recommendations = self._extract_recommendations(data, warnings)
        confidence = self._extract_confidence(data, warnings)
        reasoning = self._extract_string(
            data, "reasoning", "No reasoning provided.", warnings
        )

        # M7 structured insight fields — all optional with safe defaults
        summary = self._extract_string(
            data, "summary", explanation, warnings
        )
        key_findings = self._extract_string_list(data, "key_findings", warnings)
        risk_factors = self._extract_string_list(data, "risk_factors", warnings)
        protective_factors = self._extract_string_list(
            data, "protective_factors", warnings
        )
        lifestyle_insights = self._extract_string_list(
            data, "lifestyle_insights", warnings
        )
        follow_up_suggestions = self._extract_string_list(
            data, "follow_up_suggestions", warnings
        )

        # Safety validation on all insight fields (M7)
        insights_data = {
            "summary": summary,
            "key_findings": key_findings,
            "risk_factors": risk_factors,
            "protective_factors": protective_factors,
            "lifestyle_insights": lifestyle_insights,
            "follow_up_suggestions": follow_up_suggestions,
        }
        safe_insights = validate_ai_insights(insights_data)

        if warnings:
            logger.warning(
                "AI response parsed with %d warning(s): %s",
                len(warnings),
                "; ".join(warnings),
            )

        return ParsedAIAssessment(
            explanation=explanation,
            observations=observations,
            recommendations=recommendations,
            confidence=confidence,
            reasoning=reasoning,
            raw_response=raw_text,
            parse_warnings=warnings,
            summary=safe_insights["summary"],
            key_findings=safe_insights["key_findings"],
            risk_factors=safe_insights["risk_factors"],
            protective_factors=safe_insights["protective_factors"],
            lifestyle_insights=safe_insights["lifestyle_insights"],
            follow_up_suggestions=safe_insights["follow_up_suggestions"],
        )

    # ------------------------------------------------------------------
    # Extraction helpers
    # ------------------------------------------------------------------

    def _extract_json(self, text: str) -> str:
        stripped = text.strip()

        # Remove markdown fences
        fence_pattern = re.compile(
            r"```(?:json)?\s*([\s\S]*?)\s*```", re.IGNORECASE
        )
        match = fence_pattern.search(stripped)
        if match:
            return match.group(1).strip()

        # Find first { ... } block
        brace_match = re.search(r"\{[\s\S]*\}", stripped)
        if brace_match:
            return brace_match.group(0)

        return stripped

    def _parse_json(self, text: str) -> dict:
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise AIResponseParseError(
                f"LLM response is not valid JSON: {exc}\n"
                f"Response excerpt: {text[:300]}"
            ) from exc

        if not isinstance(data, dict):
            raise AIResponseParseError(
                f"Expected a JSON object, got {type(data).__name__}"
            )
        return data

    def _validate_required_keys(self, data: dict) -> None:
        missing = self._REQUIRED_KEYS - data.keys()
        if missing:
            raise AIResponseParseError(
                f"LLM response missing required keys: {missing}"
            )

    def _extract_string(
        self, data: dict, key: str, default: str, warnings: List[str]
    ) -> str:
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
        if value is not None:
            warnings.append(
                f"Field {key!r} expected string, got {type(value).__name__}; "
                f"using default."
            )
        return default

    def _extract_string_list(
        self, data: dict, key: str, warnings: List[str]
    ) -> List[str]:
        value = data.get(key)
        if isinstance(value, list):
            return [str(item).strip() for item in value if item]
        if value is not None:
            warnings.append(
                f"Field {key!r} expected list, got {type(value).__name__}; "
                f"using empty list."
            )
        return []

    def _extract_recommendations(
        self, data: dict, warnings: List[str]
    ) -> List[str]:
        recommendations = self._extract_string_list(
            data, "recommendations", warnings
        )
        if len(recommendations) < self._MIN_RECOMMENDATIONS:
            raise AIResponseParseError(
                "AI response contains no usable recommendations"
            )
        return recommendations

    def _extract_confidence(
        self, data: dict, warnings: List[str]
    ) -> float:
        value = data.get("confidence")

        if value is None:
            warnings.append("Field 'confidence' missing; using default 0.5.")
            return self._CONFIDENCE_DEFAULT

        try:
            score = float(value)
        except (TypeError, ValueError):
            warnings.append(
                f"Field 'confidence' cannot be converted to float; "
                f"using default {self._CONFIDENCE_DEFAULT}."
            )
            return self._CONFIDENCE_DEFAULT

        if not (self._MIN_CONFIDENCE <= score <= self._MAX_CONFIDENCE):
            warnings.append(
                f"Confidence {score} is outside [0, 1]; clamping."
            )
            score = max(
                self._MIN_CONFIDENCE, min(self._MAX_CONFIDENCE, score)
            )

        return score


# ---------------------------------------------------------------------------
# Module-level convenience
# ---------------------------------------------------------------------------

_parser = AIResponseParser()


def parse_ai_response(raw_text: str) -> ParsedAIAssessment:
    """Parse an LLM response. Convenience wrapper around AIResponseParser."""
    return _parser.parse(raw_text)
