"""
dashboard.py -- Orchestration layer aligned to actual domain.
"""

from __future__ import annotations
from datetime import datetime, timezone
from typing import Any

from backend.analytics.charts import build_chart_data
from backend.analytics.dto import DashboardData, DashboardSummary, RecentScreeningEntry
from backend.analytics.export import build_export, _patient_name
from backend.analytics.metrics import (
    _get_risk_level_str, _get_score,
    compute_ai_metrics, compute_patient_metrics,
    compute_recommendation_metrics, compute_risk_metrics, compute_screening_metrics,
)
from backend.analytics.statistics import compute_statistics
from backend.analytics.trends import compute_trends


class DashboardService:
    def __init__(self, patient_repo: Any, session_repo: Any, response_repo: Any,
                 assessment_repo: Any, recommendation_repo: Any, ai_assessment_repo: Any | None = None) -> None:
        self._patients = patient_repo
        self._sessions = session_repo
        self._responses = response_repo
        self._assessments = assessment_repo
        self._recommendations = recommendation_repo
        self._ai_assessments = ai_assessment_repo

    def get_dashboard(self, trend_days: int = 30) -> DashboardData:
        patients = self._patients.get_all()
        sessions = self._sessions.get_all()
        responses = self._responses.get_all()
        assessments = self._assessments.get_all()
        recommendations = self._recommendations.get_all()
        ai_assessments = self._ai_assessments.get_all() if self._ai_assessments else []

        patient_metrics = compute_patient_metrics(patients)
        screening_metrics = compute_screening_metrics(sessions, responses, assessments)
        risk_metrics = compute_risk_metrics(assessments)
        ai_metrics = compute_ai_metrics(ai_assessments, screening_metrics.total_screenings)
        rec_metrics = compute_recommendation_metrics(recommendations, screening_metrics.total_screenings)
        statistics = compute_statistics(patients, assessments, recommendations)
        trends = compute_trends(patients, sessions, assessments, ai_assessments, days=trend_days)
        charts = build_chart_data(statistics, trends)

        summary = DashboardSummary(
            total_patients=patient_metrics.total_patients,
            total_screenings=screening_metrics.total_screenings,
            average_risk=risk_metrics.average_risk,
            high_risk_pct=risk_metrics.high_risk_pct,
            ai_usage_pct=ai_metrics.ai_usage_pct,
            average_score=screening_metrics.average_score,
            completion_rate=screening_metrics.completion_rate,
            generated_at=datetime.now(tz=timezone.utc).isoformat(),
        )

        patient_map: dict[Any, Any] = {getattr(p, "id", None): p for p in patients}
        assessment_map: dict[Any, Any] = {getattr(a, "session_id", None): a for a in assessments}
        sorted_sessions = sorted(sessions, key=lambda s: str(getattr(s, "started_at", getattr(s, "created_at", ""))), reverse=True)[:10]

        recent = tuple(
            RecentScreeningEntry(
                session_id=str(getattr(s, "id", "")),
                patient_name=_patient_name(patient_map.get(getattr(s, "patient_id", None))),
                date=str(getattr(s, "started_at", getattr(s, "created_at", ""))),
                risk_level=_get_risk_level_str(assessment_map[getattr(s, "id")]) if assessment_map.get(getattr(s, "id")) else None,
                score=_get_score(assessment_map.get(getattr(s, "id"))) if assessment_map.get(getattr(s, "id")) else None,
                status=str(getattr(s, "status", "")),
            )
            for s in sorted_sessions
        )

        return DashboardData(
            summary=summary, patient_metrics=patient_metrics,
            screening_metrics=screening_metrics, risk_metrics=risk_metrics,
            ai_metrics=ai_metrics, recommendation_metrics=rec_metrics,
            statistics=statistics, trends=trends, charts=charts,
            recent_screenings=recent,
        )

    def get_export(self, trend_days: int = 30):
        patients = self._patients.get_all()
        sessions = self._sessions.get_all()
        responses = self._responses.get_all()
        assessments = self._assessments.get_all()
        recommendations = self._recommendations.get_all()
        ai_assessments = self._ai_assessments.get_all() if self._ai_assessments else []

        screening_metrics = compute_screening_metrics(sessions, responses, assessments)
        risk_metrics = compute_risk_metrics(assessments)
        ai_metrics = compute_ai_metrics(ai_assessments, screening_metrics.total_screenings)
        patient_metrics = compute_patient_metrics(patients)

        summary = DashboardSummary(
            total_patients=patient_metrics.total_patients,
            total_screenings=screening_metrics.total_screenings,
            average_risk=risk_metrics.average_risk,
            high_risk_pct=risk_metrics.high_risk_pct,
            ai_usage_pct=ai_metrics.ai_usage_pct,
            average_score=screening_metrics.average_score,
            completion_rate=screening_metrics.completion_rate,
            generated_at=datetime.now(tz=timezone.utc).isoformat(),
        )
        statistics = compute_statistics(patients, assessments, recommendations)
        trends = compute_trends(patients, sessions, assessments, ai_assessments, days=trend_days)
        return build_export(summary=summary, statistics=statistics, trends=trends, sessions=sessions, patients=patients, assessments=assessments)