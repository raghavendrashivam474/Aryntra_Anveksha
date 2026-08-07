"""
BT-106 | Report Builders
Transforms domain objects (dicts / ORM models) into report DTOs.
Read-only - never writes to the database.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from reports.dto import (
    AIInsights,
    AssessmentSummary,
    HealthReport,
    PatientInformation,
    RecommendationItem,
    RecommendationSection,
    ReportHeader,
    ScreeningSummary,
)
from reports import formatter


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get(obj: Any, *keys: str, default=None):
    """
    Flexible attribute/key accessor.
    Works with dicts, ORM models, and dataclasses.
    """
    for key in keys:
        if obj is None:
            return default
        if isinstance(obj, dict):
            obj = obj.get(key)
        else:
            obj = getattr(obj, key, None)
    return obj if obj is not None else default


def _to_dt(value: Any) -> Optional[datetime]:
    """Convert string ISO timestamps or passthrough datetime objects."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(str(value))
    except (ValueError, TypeError):
        return None


def _now_utc() -> datetime:
    """Return current UTC time. Compatible with Python 3.11+."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


# ---------------------------------------------------------------------------
# Section builders
# ---------------------------------------------------------------------------

def build_header(
    screening_id: str,
    template_name: str = "health_screening",
) -> ReportHeader:
    return ReportHeader(
        report_id=str(uuid.uuid4()),
        screening_id=str(screening_id),
        generated_at=_now_utc(),
        template_name=template_name,
    )


def build_patient_section(patient: Any) -> PatientInformation:
    dob        = _get(patient, "date_of_birth")
    gender_raw = _get(patient, "gender", default="")

    return PatientInformation(
        patient_id=str(_get(patient, "id", default="unknown")),
        full_name=_get(patient, "full_name", default="Unknown Patient"),
        date_of_birth=str(dob) if dob else None,
        age_display=formatter.format_age(str(dob) if dob else None),
        gender=formatter.format_gender(gender_raw),
        contact_number=_get(patient, "contact_number"),
        email=_get(patient, "email"),
    )


def build_screening_section(screening: Any, response_count: int) -> ScreeningSummary:
    started   = _to_dt(_get(screening, "created_at"))
    completed = _to_dt(_get(screening, "completed_at"))

    return ScreeningSummary(
        screening_id=str(_get(screening, "id", default="unknown")),
        screening_type=formatter.format_screening_type(_get(screening, "screening_type")),
        status=str(_get(screening, "status", default="UNKNOWN")).upper(),
        started_at=started,
        completed_at=completed,
        duration_display=formatter.format_duration(started, completed),
        total_responses=response_count,
    )


def build_assessment_section(assessment: Any) -> AssessmentSummary:
    risk_level = str(_get(assessment, "risk_level", default="UNKNOWN")).upper()
    score      = float(_get(assessment, "risk_score", default=0.0))

    return AssessmentSummary(
        assessment_id=str(_get(assessment, "id", default="unknown")),
        risk_level=risk_level,
        risk_score=score,
        risk_score_display=formatter.format_risk_score(score),
        risk_label=formatter.format_risk_label(risk_level),
        assessed_at=_to_dt(_get(assessment, "created_at")),
    )


def build_ai_section(ai_result: Any) -> Optional[AIInsights]:
    if ai_result is None:
        return None

    confidence   = float(_get(ai_result, "confidence_score", default=0.0))
    findings_raw = _get(ai_result, "key_findings", default=[])

    if isinstance(findings_raw, str):
        findings = tuple(f.strip() for f in findings_raw.splitlines() if f.strip())
    else:
        findings = tuple(findings_raw)

    return AIInsights(
        ai_risk_level=str(_get(ai_result, "risk_level", default="UNKNOWN")).upper(),
        confidence_score=confidence,
        confidence_display=formatter.format_confidence(confidence),
        summary=str(_get(ai_result, "summary", default="")),
        key_findings=findings,
        analysed_at=_to_dt(_get(ai_result, "created_at")),
    )


def build_recommendation_section(recommendations: list) -> RecommendationSection:
    raw = []
    for rec in recommendations:
        raw.append({
            "priority":    int(_get(rec, "priority", default=99)),
            "category":    str(_get(rec, "category", default="General")),
            "title":       str(_get(rec, "title", default="")),
            "description": str(_get(rec, "description", default="")),
            "urgency":     str(_get(rec, "urgency", default="ROUTINE")).upper(),
        })

    sorted_raw = formatter.sort_recommendations(raw)

    items = tuple(
        RecommendationItem(
            priority=r["priority"],
            category=r["category"],
            title=r["title"],
            description=r["description"],
            urgency=r["urgency"],
        )
        for r in sorted_raw
    )

    immediate = sum(1 for i in items if i.urgency == "IMMEDIATE")

    return RecommendationSection(
        total_count=len(items),
        immediate_count=immediate,
        items=items,
    )


# ---------------------------------------------------------------------------
# Full report assembly
# ---------------------------------------------------------------------------

def build_report(
    screening: Any,
    patient: Any,
    assessment: Any,
    ai_result: Any,
    recommendations: list,
    response_count: int,
    template_name: str = "health_screening",
) -> HealthReport:
    """
    Assemble a complete HealthReport DTO from domain objects.
    Single entry-point called by ReportService.
    """
    header         = build_header(str(_get(screening, "id")), template_name)
    patient_dto    = build_patient_section(patient)
    screening_dto  = build_screening_section(screening, response_count)
    assessment_dto = build_assessment_section(assessment)
    ai_dto         = build_ai_section(ai_result)
    recs_dto       = build_recommendation_section(recommendations)

    return HealthReport(
        header=header,
        patient=patient_dto,
        screening=screening_dto,
        assessment=assessment_dto,
        ai_insights=ai_dto,
        recommendations=recs_dto,
    )