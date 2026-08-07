"""
export.py -- Structured export objects aligned to actual domain.
"""

from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Sequence

from backend.analytics.dto import DashboardExport, DashboardSummary, StatisticsData, TrendMetrics
from backend.analytics.metrics import _get_risk_level_str, _get_score


def _patient_name(patient: Any | None) -> str:
    if patient is None:
        return "Unknown"
    name = getattr(patient, "full_name", None)
    if name:
        return str(name).strip() or "Unknown"
    return "Unknown"


def _session_to_row(session: Any, patient: Any | None, assessment: Any | None) -> dict[str, Any]:
    return {
        "session_id": str(getattr(session, "id", "")),
        "patient_id": str(getattr(patient, "id", "")) if patient else "",
        "patient_name": _patient_name(patient),
        "started_at": str(getattr(session, "started_at", getattr(session, "created_at", ""))),
        "status": str(getattr(session, "status", "")),
        "score": _get_score(assessment) if assessment else None,
        "risk_level": _get_risk_level_str(assessment) if assessment else None,
    }


def build_export(summary: DashboardSummary, statistics: StatisticsData, trends: TrendMetrics, sessions: Sequence[Any], patients: Sequence[Any], assessments: Sequence[Any]) -> DashboardExport:
    patient_map: dict[Any, Any] = {getattr(p, "id", None): p for p in patients}
    assessment_map: dict[Any, Any] = {getattr(a, "session_id", None): a for a in assessments}
    rows = tuple(
        _session_to_row(s, patient_map.get(getattr(s, "patient_id", None)), assessment_map.get(getattr(s, "id", None)))
        for s in sessions
    )
    return DashboardExport(
        generated_at=datetime.now(tz=timezone.utc).isoformat(),
        summary=summary, statistics=statistics, trends=trends, raw_rows=rows,
    )