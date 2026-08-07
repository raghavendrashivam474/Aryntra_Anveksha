"""
metrics.py -- Pure KPI computation functions.

Aligned to actual domain entities:
    Patient:          .full_name, .age (int), .gender (str)
    ScreeningSession: .started_at, .completed_at, .status (SessionStatus enum)
    RiskAssessment:   .total_score (float), .risk_level (RiskLevel enum)
    PatientResponse:  .session_id, .score (float|None)
    Recommendation:   .priority (RecommendationPriority enum), .title, .description
    AIAssessmentResult: not persisted - ai_assessment_repo not used
"""

from __future__ import annotations
from typing import Any, Sequence

from backend.analytics.dto import (
    AIMetrics, PatientMetrics, RecommendationMetrics,
    RiskMetrics, ScreeningMetrics,
)


def _safe_mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _safe_ratio(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def _normalise_gender(patient: Any) -> str:
    raw = getattr(patient, "gender", "") or ""
    return raw.strip().lower()


def _get_status_value(session: Any) -> str:
    """Extract status as lowercase string, handling both enum and str."""
    status = getattr(session, "status", None)
    if status is None:
        return ""
    if hasattr(status, "value"):
        return str(status.value).strip().lower()
    return str(status).strip().lower()


def _is_complete(session: Any) -> bool:
    return _get_status_value(session) == "completed"


def _get_risk_level_str(assessment: Any) -> str:
    """Extract risk_level as lowercase string, handling both enum and str."""
    rl = getattr(assessment, "risk_level", None)
    if rl is None:
        return ""
    if hasattr(rl, "value"):
        return str(rl.value).strip().lower()
    return str(rl).strip().lower()


def _get_score(assessment: Any) -> float | None:
    """Get score from assessment - handles both .score and .total_score."""
    score = getattr(assessment, "total_score", None)
    if score is None:
        score = getattr(assessment, "score", None)
    if score is not None:
        try:
            return float(score)
        except (TypeError, ValueError):
            return None
    return None


def _get_priority_str(recommendation: Any) -> str:
    """Extract priority as lowercase string, handling enum and str."""
    p = getattr(recommendation, "priority", None)
    if p is None:
        return ""
    if hasattr(p, "value"):
        return str(p.value).strip().lower()
    return str(p).strip().lower()


def compute_patient_metrics(patients: Sequence[Any]) -> PatientMetrics:
    total = len(patients)
    male = sum(1 for p in patients if _normalise_gender(p) == "male")
    female = sum(1 for p in patients if _normalise_gender(p) == "female")
    other = total - male - female

    ages: list[int] = []
    for p in patients:
        age = getattr(p, "age", None)
        if age is not None and isinstance(age, int) and not isinstance(age, bool):
            ages.append(age)

    return PatientMetrics(
        total_patients=total, male_count=male, female_count=female,
        other_gender_count=other,
        average_age=_safe_mean([float(a) for a in ages]),
        youngest_age=min(ages) if ages else None,
        oldest_age=max(ages) if ages else None,
    )


def compute_screening_metrics(
    sessions: Sequence[Any], responses: Sequence[Any], assessments: Sequence[Any],
) -> ScreeningMetrics:
    total = len(sessions)
    completed = sum(1 for s in sessions if _is_complete(s))

    scores = [s for a in assessments if (s := _get_score(a)) is not None]

    session_ids = {getattr(s, "id", None) for s in sessions}
    resp_counts: dict[Any, int] = {}
    for r in responses:
        sid = getattr(r, "session_id", None)
        if sid in session_ids:
            resp_counts[sid] = resp_counts.get(sid, 0) + 1
    avg_resp = _safe_mean([float(v) for v in resp_counts.values()]) if resp_counts else 0.0

    times: list[float] = []
    for s in sessions:
        if _is_complete(s):
            started = getattr(s, "started_at", None)
            ended = getattr(s, "completed_at", None)
            if started and ended:
                try:
                    delta = (ended - started).total_seconds()
                    if delta >= 0:
                        times.append(delta)
                except TypeError:
                    pass

    return ScreeningMetrics(
        total_screenings=total, completed_screenings=completed,
        completion_rate=_safe_ratio(completed, total),
        average_score=_safe_mean(scores),
        average_responses_per_session=avg_resp,
        average_completion_time_sec=_safe_mean(times) if times else None,
    )


def compute_risk_metrics(assessments: Sequence[Any]) -> RiskMetrics:
    total = len(assessments)
    low = sum(1 for a in assessments if _get_risk_level_str(a) == "low")
    medium = sum(1 for a in assessments if _get_risk_level_str(a) == "medium")
    high = sum(1 for a in assessments if _get_risk_level_str(a) == "high")
    scores = [s for a in assessments if (s := _get_score(a)) is not None]
    return RiskMetrics(
        total_assessments=total, low_risk_count=low,
        medium_risk_count=medium, high_risk_count=high,
        average_risk=_safe_mean(scores), high_risk_pct=_safe_ratio(high, total),
    )


def compute_ai_metrics(ai_assessments: Sequence[Any], total_screenings: int) -> AIMetrics:
    total_ai = len(ai_assessments)
    conf = []
    for a in ai_assessments:
        c = getattr(a, "ai_confidence", None)
        if c is None:
            c = getattr(a, "confidence", None)
        if c is not None:
            try:
                conf.append(float(c))
            except (TypeError, ValueError):
                pass

    ollama = sum(1 for a in ai_assessments
                 if str(getattr(a, "ai_provider", getattr(a, "provider", "")) or "").strip().lower() == "ollama")
    openai_c = sum(1 for a in ai_assessments
                   if str(getattr(a, "ai_provider", getattr(a, "provider", "")) or "").strip().lower() == "openai")
    return AIMetrics(
        total_ai_assessments=total_ai, ai_usage_pct=_safe_ratio(total_ai, total_screenings),
        average_confidence=_safe_mean(conf), ollama_count=ollama, openai_count=openai_c,
    )


def compute_recommendation_metrics(recommendations: Sequence[Any], total_screenings: int) -> RecommendationMetrics:
    total = len(recommendations)
    priority_counts: dict[str, int] = {}
    for r in recommendations:
        p = _get_priority_str(r)
        if p:
            priority_counts[p] = priority_counts.get(p, 0) + 1
    most_common = max(priority_counts, key=lambda k: priority_counts[k]) if priority_counts else None
    return RecommendationMetrics(
        total_recommendations=total,
        average_recommendations_per_session=_safe_ratio(total, total_screenings),
        most_common_category=most_common,
    )