"""
backend/decision_engine/prompts.py

Prompt construction for AI health screening analysis.

Converts patient demographics, screening responses, and deterministic
results into a structured prompt that instructs the LLM to return
a well-defined JSON object.

M7 changes:
    - PROMPT_VERSION constant added for traceability.
    - JSON schema updated to request structured insight fields:
      summary, key_findings, risk_factors, protective_factors,
      lifestyle_insights, follow_up_suggestions.
    - Legacy fields (explanation, observations, recommendations,
      confidence, reasoning) retained for backward compatibility
      with the existing parser and merger.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import List, Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Prompt versioning (M7)
# Every AI result can be associated with the prompt version that produced it.
# Increment this when the prompt structure changes meaningfully.
# ---------------------------------------------------------------------------

PROMPT_VERSION = "screening-insights-v1"


# ---------------------------------------------------------------------------
# Data transfer objects — no dependency on ORM or domain models
# ---------------------------------------------------------------------------


@dataclass
class PatientContext:
    """Demographic information included in the prompt."""

    patient_id: str
    age: Optional[int] = None
    gender: Optional[str] = None
    medical_history: Optional[str] = None


@dataclass
class ResponseContext:
    """A single question-answer pair for the prompt."""

    question_text: str
    answer_value: str
    category: Optional[str] = None


@dataclass
class ScreeningContext:
    """Complete context required to build a screening prompt."""

    screening_id: str
    patient: PatientContext
    responses: List[ResponseContext]
    deterministic_score: float
    deterministic_risk_level: str
    max_possible_score: Optional[float] = None


# ---------------------------------------------------------------------------
# Prompt builder
# ---------------------------------------------------------------------------

_SYSTEM_PREAMBLE = """\
You are a clinical decision support assistant analysing a completed health screening.

Your role is to augment a deterministic risk engine with nuanced clinical observations.
You do NOT replace the deterministic result — you enhance it with explanation and
personalised guidance.

You are NOT a diagnostic authority. Do not state that the patient has any specific
condition or disease. Do not recommend specific medications, dosages, or treatments.
Use language that acknowledges uncertainty and encourages professional consultation.

Respond ONLY with a single valid JSON object. Do not include markdown fences,
commentary, or any text outside the JSON.\
"""

_JSON_SCHEMA = """\
{
  "explanation": "<one paragraph explaining the overall risk level to the patient in plain language>",
  "observations": [
    "<specific observation drawn from the responses>",
    "<specific observation drawn from the responses>"
  ],
  "recommendations": [
    "<specific, actionable recommendation>",
    "<specific, actionable recommendation>"
  ],
  "confidence": <float between 0.0 and 1.0 indicating your confidence in this analysis>,
  "reasoning": "<brief clinical reasoning that connects the responses to the risk level>",
  "summary": "<one or two sentences summarising the screening result for the patient>",
  "key_findings": [
    "<a specific finding from the patient responses>",
    "<a specific finding from the patient responses>"
  ],
  "risk_factors": [
    "<a factor identified in the responses that elevates risk>",
    "<a factor identified in the responses that elevates risk>"
  ],
  "protective_factors": [
    "<a factor identified in the responses that reduces or buffers risk>",
    "<a factor identified in the responses that reduces or buffers risk>"
  ],
  "lifestyle_insights": [
    "<an observation about a lifestyle pattern visible in the responses>",
    "<an observation about a lifestyle pattern visible in the responses>"
  ],
  "follow_up_suggestions": [
    "<a non-prescriptive suggestion for a next step the patient could discuss with a professional>",
    "<a non-prescriptive suggestion for a next step the patient could discuss with a professional>"
  ]
}\
"""


def build_screening_prompt(context: ScreeningContext) -> str:
    """
    Construct a complete prompt from screening context.

    The prompt instructs the LLM to:
    - Acknowledge the deterministic score and risk level.
    - Explain the result in patient-friendly language.
    - Identify specific observations from the responses.
    - Generate personalised recommendations.
    - Provide structured health insights (M7).
    - Provide a confidence score.
    - Return everything as a single JSON object.

    Returns:
        str: Complete prompt ready for submission to a provider.
    """
    patient_block   = _build_patient_block(context.patient)
    responses_block = _build_responses_block(context.responses)
    score_block     = _build_score_block(context)

    prompt = (
        f"{_SYSTEM_PREAMBLE}\n\n"
        f"--- PATIENT DEMOGRAPHICS ---\n"
        f"{patient_block}\n\n"
        f"--- SCREENING RESPONSES ---\n"
        f"{responses_block}\n\n"
        f"--- DETERMINISTIC ASSESSMENT ---\n"
        f"{score_block}\n\n"
        f"--- REQUIRED OUTPUT FORMAT ---\n"
        f"Return exactly this JSON structure (fill in the values):\n\n"
        f"{_JSON_SCHEMA}\n\n"
        f"Important rules:\n"
        f"1. Base your analysis strictly on the information provided above.\n"
        f"2. Do not invent symptoms or conditions not present in the responses.\n"
        f"3. Do not state the patient has any specific disease or condition.\n"
        f"4. Do not recommend specific medications, dosages, or treatments.\n"
        f"5. Recommendations and follow_up_suggestions must encourage professional consultation.\n"
        f"6. Plain language — the patient will read the explanation and summary directly.\n"
        f"7. Return ONLY the JSON object. Nothing else.\n"
        f"8. Prompt version: {PROMPT_VERSION}\n"
    )

    logger.debug(
        "Built prompt for screening %s (%d responses, %d chars, version=%s)",
        context.screening_id,
        len(context.responses),
        len(prompt),
        PROMPT_VERSION,
    )

    return prompt


# ---------------------------------------------------------------------------
# Block builders
# ---------------------------------------------------------------------------


def _build_patient_block(patient: PatientContext) -> str:
    lines = [f"Patient ID: {patient.patient_id}"]
    if patient.age is not None:
        lines.append(f"Age: {patient.age}")
    if patient.gender:
        lines.append(f"Gender: {patient.gender}")
    if patient.medical_history:
        lines.append(f"Relevant medical history: {patient.medical_history}")
    return "\n".join(lines)


def _build_responses_block(responses: List[ResponseContext]) -> str:
    if not responses:
        return "No responses recorded."
    lines = []
    for i, r in enumerate(responses, start=1):
        category = f" [{r.category}]" if r.category else ""
        lines.append(f"{i}. {r.question_text}{category}")
        lines.append(f"   Answer: {r.answer_value}")
    return "\n".join(lines)


def _build_score_block(context: ScreeningContext) -> str:
    lines = [
        f"Risk Level: {context.deterministic_risk_level.upper()}",
        f"Score: {context.deterministic_score:.1f}",
    ]
    if context.max_possible_score is not None:
        pct = (context.deterministic_score / context.max_possible_score) * 100
        lines.append(
            f"Score as Percentage: {pct:.1f}% of maximum "
            f"({context.max_possible_score:.0f})"
        )
    return "\n".join(lines)
