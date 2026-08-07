"""
BT-106 | Report Service
Orchestrates data loading and report assembly.
Read-only - never modifies the database.
"""

from __future__ import annotations

from typing import Any, Optional

from reports import builders
from reports.dto import HealthReport
from reports.exporters import CSVExporter, JSONExporter, PDFExporter


class ReportNotFoundError(Exception):
    """Raised when required data is missing for a given screening."""


class ReportService:
    """
    Main entry point for the reporting module.
    Accepts any repository object that implements the expected interface.
    """

    def __init__(
        self,
        screening_repository,
        patient_repository,
        assessment_repository,
        recommendation_repository,
        response_repository,
        ai_repository=None,
    ):
        self._screenings      = screening_repository
        self._patients        = patient_repository
        self._assessments     = assessment_repository
        self._recommendations = recommendation_repository
        self._responses       = response_repository
        self._ai              = ai_repository

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_report(
        self,
        screening_id: str,
        template_name: str = "health_screening",
    ) -> HealthReport:
        """Load all data for a screening and build a HealthReport."""
        screening  = self._load_screening(screening_id)
        patient    = self._load_patient(screening)
        assessment = self._load_assessment(screening_id)
        ai_result  = self._load_ai(screening_id)
        recs       = self._load_recommendations(screening_id)
        resp_count = self._count_responses(screening_id)

        return builders.build_report(
            screening=screening,
            patient=patient,
            assessment=assessment,
            ai_result=ai_result,
            recommendations=recs,
            response_count=resp_count,
            template_name=template_name,
        )

    def export_json(self, screening_id: str) -> str:
        return JSONExporter().export(self.get_report(screening_id))

    def export_csv(self, screening_id: str) -> str:
        return CSVExporter().export(self.get_report(screening_id))

    def export_pdf(self, screening_id: str, template_name: str = "health_screening") -> bytes:
        report = self.get_report(screening_id, template_name=template_name)
        return PDFExporter().export(report, template_name=template_name)

    def get_summary(self, screening_id: str) -> dict:
        report = self.get_report(screening_id)
        return {
            "report_id":           report.header.report_id,
            "screening_id":        report.header.screening_id,
            "generated_at":        report.header.generated_at.isoformat(),
            "patient_name":        report.patient.full_name,
            "risk_level":          report.assessment.risk_level,
            "risk_score":          report.assessment.risk_score,
            "risk_label":          report.assessment.risk_label,
            "ai_risk_level":       report.ai_insights.ai_risk_level if report.ai_insights else None,
            "confidence":          report.ai_insights.confidence_display if report.ai_insights else None,
            "recommendation_count": report.recommendations.total_count,
            "immediate_count":     report.recommendations.immediate_count,
        }

    # ------------------------------------------------------------------
    # Private loaders
    # ------------------------------------------------------------------

    def _load_screening(self, screening_id: str) -> Any:
        screening = self._screenings.get_by_id(screening_id)
        if screening is None:
            raise ReportNotFoundError(f"Screening not found: {screening_id}")
        return screening

    def _load_patient(self, screening: Any) -> Any:
        patient_id = self._extract_id(screening, "patient_id")
        patient    = self._patients.get_by_id(patient_id)
        if patient is None:
            raise ReportNotFoundError(f"Patient not found: {patient_id}")
        return patient

    def _load_assessment(self, screening_id: str) -> Any:
        assessment = self._assessments.get_by_screening_id(screening_id)
        if assessment is None:
            raise ReportNotFoundError(f"Assessment not found for screening: {screening_id}")
        return assessment

    def _load_ai(self, screening_id: str) -> Optional[Any]:
        if self._ai is None:
            return None
        try:
            return self._ai.get_by_screening_id(screening_id)
        except Exception:
            return None

    def _load_recommendations(self, screening_id: str) -> list:
        try:
            return self._recommendations.get_by_screening_id(screening_id) or []
        except Exception:
            return []

    def _count_responses(self, screening_id: str) -> int:
        try:
            return len(self._responses.get_by_screening_id(screening_id) or [])
        except Exception:
            return 0

    @staticmethod
    def _extract_id(obj: Any, key: str) -> Any:
        if isinstance(obj, dict):
            return obj.get(key)
        return getattr(obj, key, None)