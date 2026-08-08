"""
backend/decision_engine/safety.py

AI output safety validation (M7).

Enforces the healthcare safety boundary:
    The AI must not act as a diagnostic authority.
    The AI must not prescribe medications or treatments.
    The AI must not make definitive disease claims.

Pipeline position:
    LLM output
        -> Parser
        -> SafetyValidator      <-- this module
        -> AIHealthInsights
        -> Combined result

Design:
    - Pattern-based detection of unsafe language.
    - Any flagged content is replaced with a safe fallback string.
    - The screening result is never destroyed — safe fallback is used.
    - Validation warnings are logged for observability.

This is intentionally kept simple and independent of providers.
M8 (Audit & Compliance) will consume the safety metadata.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import List

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Unsafe pattern definitions
# ---------------------------------------------------------------------------

# Patterns that indicate the AI is making definitive diagnostic claims.
# We check lowercased text so matching is case-insensitive.
_DIAGNOSTIC_PATTERNS: List[re.Pattern] = [
    re.compile(r"\byou (definitely |certainly |clearly )?(have|suffer from|are diagnosed with)\b"),
    re.compile(r"\byou (have|are suffering from) (diabetes|cancer|hypertension|disease)\b"),
    re.compile(r"\bdiagnosis (is|confirms)\b"),
    re.compile(r"\bconfirmed (diagnosis|condition)\b"),
]

# Patterns that indicate prescriptive medication or treatment instructions.
_PRESCRIPTIVE_PATTERNS: List[re.Pattern] = [
    re.compile(r"\btake (medication|drug|pill|tablet|dose|mg|ml)\b"),
    re.compile(r"\bstop (taking\s+)?(your\s+)?(medication|drug|pill|tablet)\b"),
    re.compile(r"\bprescri(be|ption)\b"),
    re.compile(r"\bdosage of\b"),
    re.compile(r"\b\d+\s*(mg|ml|mcg|units?)\b"),
]

# Safe replacement text applied to any flagged string.
_SAFE_REPLACEMENT = (
    "Please consult a qualified healthcare professional "
    "to discuss your screening results and any health concerns."
)


# ---------------------------------------------------------------------------
# Result object
# ---------------------------------------------------------------------------

@dataclass
class SafetyValidationResult:
    """
    Result of safety validation on a single text value or list.

    Attributes:
        original:  The original text before validation.
        safe_text: The validated (possibly replaced) text.
        flagged:   True if unsafe content was detected and replaced.
        reasons:   Human-readable descriptions of what was flagged.
    """

    original: str
    safe_text: str
    flagged: bool = False
    reasons: List[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Validator
# ---------------------------------------------------------------------------

class AIOutputSafetyValidator:
    """
    Validates AI-generated text against the healthcare safety boundary.

    Usage:
        validator = AIOutputSafetyValidator()
        result = validator.validate_text("You have diabetes.")
        if result.flagged:
            use result.safe_text instead
    """

    def validate_text(self, text: str) -> SafetyValidationResult:
        """
        Validate a single string.

        Returns SafetyValidationResult.
        If flagged, safe_text contains the replacement.
        If clean, safe_text == original.
        """
        if not text or not text.strip():
            return SafetyValidationResult(
                original=text, safe_text=text, flagged=False
            )

        lowered = text.lower()
        reasons: List[str] = []

        for pattern in _DIAGNOSTIC_PATTERNS:
            if pattern.search(lowered):
                reasons.append(
                    f"Diagnostic authority claim detected: pattern={pattern.pattern!r}"
                )

        for pattern in _PRESCRIPTIVE_PATTERNS:
            if pattern.search(lowered):
                reasons.append(
                    f"Prescriptive content detected: pattern={pattern.pattern!r}"
                )

        if reasons:
            logger.warning(
                "AI safety violation detected (%d reason(s)): %s | text_excerpt=%r",
                len(reasons),
                "; ".join(reasons),
                text[:120],
            )
            return SafetyValidationResult(
                original=text,
                safe_text=_SAFE_REPLACEMENT,
                flagged=True,
                reasons=reasons,
            )

        return SafetyValidationResult(
            original=text, safe_text=text, flagged=False
        )

    def validate_list(self, items: List[str]) -> List[str]:
        """
        Validate a list of strings.

        Returns a new list where any flagged item is replaced.
        Items that pass validation are returned unchanged.
        """
        result = []
        for item in items:
            validated = self.validate_text(item)
            result.append(validated.safe_text)
        return result

    def validate_insights_dict(self, data: dict) -> dict:
        """
        Validate all string and list fields in a parsed insights dict.

        Operates on the dict produced by the parser before conversion
        to AIHealthInsights. Modifies a copy — never mutates the input.

        Expected keys:
            summary, key_findings, risk_factors, protective_factors,
            lifestyle_insights, follow_up_suggestions
        """
        out = dict(data)

        string_fields = ["summary"]
        list_fields = [
            "key_findings", "risk_factors", "protective_factors",
            "lifestyle_insights", "follow_up_suggestions",
        ]

        for key in string_fields:
            if key in out and isinstance(out[key], str):
                out[key] = self.validate_text(out[key]).safe_text

        for key in list_fields:
            if key in out and isinstance(out[key], list):
                out[key] = self.validate_list(out[key])

        return out


# ---------------------------------------------------------------------------
# Module-level convenience
# ---------------------------------------------------------------------------

_validator = AIOutputSafetyValidator()


def validate_ai_text(text: str) -> SafetyValidationResult:
    """Validate a single AI-generated string. Convenience wrapper."""
    return _validator.validate_text(text)


def validate_ai_insights(data: dict) -> dict:
    """Validate all fields in an insights dict. Convenience wrapper."""
    return _validator.validate_insights_dict(data)
