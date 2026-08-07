"""
BT-106 | Report Exporters
Transforms a HealthReport DTO into JSON, CSV, or PDF bytes.
Each exporter is a pure function - no side effects, no DB access.
"""

from __future__ import annotations

import csv
import dataclasses
import io
import json
import textwrap
from datetime import datetime
from typing import Any

from reports.dto import HealthReport
from reports import formatter, templates


# ---------------------------------------------------------------------------
# Shared serialisation helper
# ---------------------------------------------------------------------------

def _serialise(obj: Any) -> Any:
    """
    Recursively convert a value to a JSON-safe type.

    Walks dataclass fields one-by-one so every nested value passes
    through this function before json.dumps ever sees it.

    dataclasses.asdict() is intentionally NOT used here because it
    returns raw datetime objects that json.dumps cannot handle.
    """
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return {
            f.name: _serialise(getattr(obj, f.name))
            for f in dataclasses.fields(obj)
        }
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, (list, tuple)):
        return [_serialise(item) for item in obj]
    if isinstance(obj, dict):
        return {k: _serialise(v) for k, v in obj.items()}
    return obj


# ---------------------------------------------------------------------------
# JSON Exporter
# ---------------------------------------------------------------------------

class JSONExporter:
    """Serialise a HealthReport to a UTF-8 JSON string."""

    def export(self, report: HealthReport) -> str:
        payload = _serialise(report)
        return json.dumps(payload, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# CSV Exporter
# ---------------------------------------------------------------------------

class CSVExporter:
    """Flatten a HealthReport into a single CSV row with headers."""

    def export(self, report: HealthReport) -> str:
        buffer = io.StringIO()
        writer = csv.writer(buffer)

        headers = [
            "Report ID",
            "Generated At",
            "Screening ID",
            "Template",
            "Patient ID",
            "Patient Name",
            "Date of Birth",
            "Age",
            "Gender",
            "Contact Number",
            "Email",
            "Screening Type",
            "Screening Status",
            "Started At",
            "Completed At",
            "Duration",
            "Total Responses",
            "Risk Level",
            "Risk Score",
            "Risk Label",
            "Assessed At",
            "AI Risk Level",
            "AI Confidence",
            "AI Summary",
            "Recommendation Count",
            "Immediate Recommendations",
        ]

        p  = report.patient
        sc = report.screening
        a  = report.assessment
        ai = report.ai_insights
        rc = report.recommendations

        values = [
            report.header.report_id,
            formatter.format_datetime(report.header.generated_at),
            report.header.screening_id,
            report.header.template_name,
            p.patient_id,
            p.full_name,
            p.date_of_birth or "",
            p.age_display,
            p.gender,
            p.contact_number or "",
            p.email or "",
            sc.screening_type,
            sc.status,
            formatter.format_datetime(sc.started_at),
            formatter.format_datetime(sc.completed_at),
            sc.duration_display,
            sc.total_responses,
            a.risk_level,
            a.risk_score,
            a.risk_label,
            formatter.format_datetime(a.assessed_at),
            ai.ai_risk_level if ai else "",
            ai.confidence_display if ai else "",
            ai.summary if ai else "",
            rc.total_count,
            rc.immediate_count,
        ]

        writer.writerow(headers)
        writer.writerow(values)
        return buffer.getvalue()


# ---------------------------------------------------------------------------
# PDF Exporter  (structured text layout - stdlib only)
# ---------------------------------------------------------------------------

class PDFExporter:
    """
    Generate a professionally structured text-based report.
    Uses only the Python standard library.
    Replace _render_* methods to upgrade to a binary PDF library.
    """

    _PAGE_WIDTH = 80
    _INDENT     = "    "

    def export(self, report: HealthReport, template_name: str = "health_screening") -> bytes:
        tmpl  = templates.get_template(template_name)
        lines = self._render(report, tmpl)
        text  = "\n".join(lines)
        return text.encode("utf-8")

    def _render(self, report: HealthReport, tmpl) -> list:
        out = []
        out += self._cover(report, tmpl)

        for section in tmpl.section_order:
            if section == "header":
                continue
            elif section == "patient" and tmpl.show_patient_contact:
                out += self._patient_section(report.patient)
            elif section == "screening":
                out += self._screening_section(report.screening)
            elif section == "assessment":
                out += self._assessment_section(report.assessment)
            elif section == "ai_insights" and tmpl.show_ai_insights and report.ai_insights:
                out += self._ai_section(report.ai_insights)
            elif section == "recommendations" and tmpl.show_recommendations:
                out += self._recommendations_section(report.recommendations)
            elif section == "disclaimer" and tmpl.show_disclaimer:
                out += self._disclaimer_section(report.disclaimer)

        if tmpl.show_footer:
            out += self._footer(report, tmpl)

        return out

    def _cover(self, report: HealthReport, tmpl) -> list:
        w   = self._PAGE_WIDTH
        sep = "=" * w
        return [
            sep,
            tmpl.organisation.center(w),
            tmpl.title.center(w),
            tmpl.subtitle.center(w),
            sep,
            f"  Report ID   : {report.header.report_id}",
            f"  Screening   : {report.header.screening_id}",
            f"  Generated   : {formatter.format_datetime(report.header.generated_at)}",
            f"  Template    : {report.header.template_name}",
            sep,
            "",
        ]

    def _section_header(self, title: str) -> list:
        w   = self._PAGE_WIDTH
        sep = "-" * w
        return [sep, f"  {title.upper()}", sep]

    def _patient_section(self, p) -> list:
        lines = self._section_header("Patient Information")
        lines += [
            f"  Name          : {p.full_name}",
            f"  Patient ID    : {p.patient_id}",
            f"  Date of Birth : {p.date_of_birth or 'Not recorded'}",
            f"  Age           : {p.age_display}",
            f"  Gender        : {p.gender}",
            f"  Contact       : {p.contact_number or 'Not provided'}",
            f"  Email         : {p.email or 'Not provided'}",
            "",
        ]
        return lines

    def _screening_section(self, sc) -> list:
        lines = self._section_header("Screening Summary")
        lines += [
            f"  Screening ID  : {sc.screening_id}",
            f"  Type          : {sc.screening_type}",
            f"  Status        : {sc.status}",
            f"  Started       : {formatter.format_datetime(sc.started_at)}",
            f"  Completed     : {formatter.format_datetime(sc.completed_at)}",
            f"  Duration      : {sc.duration_display}",
            f"  Responses     : {sc.total_responses}",
            "",
        ]
        return lines

    def _assessment_section(self, a) -> list:
        lines = self._section_header("Risk Assessment")
        lines += [
            f"  Risk Level    : {a.risk_level}",
            f"  Risk Score    : {a.risk_score_display}",
            f"  Assessment    : {a.risk_label}",
            f"  Assessed At   : {formatter.format_datetime(a.assessed_at)}",
            "",
        ]
        return lines

    def _ai_section(self, ai) -> list:
        lines = self._section_header("AI Health Assessment")
        lines += [
            f"  AI Risk Level : {ai.ai_risk_level}",
            f"  Confidence    : {ai.confidence_display}",
            f"  Summary       : {ai.summary}",
            "",
            "  Key Findings:",
        ]
        for finding in ai.key_findings:
            wrapped = textwrap.wrap(finding, width=self._PAGE_WIDTH - 8)
            for i, part in enumerate(wrapped):
                prefix = "    - " if i == 0 else "      "
                lines.append(f"{prefix}{part}")
        lines.append("")
        return lines

    def _recommendations_section(self, rc) -> list:
        lines = self._section_header("Recommendations")
        lines.append(
            f"  Total: {rc.total_count}  |  Immediate: {rc.immediate_count}"
        )
        lines.append("")
        for item in rc.items:
            lines += [
                f"  [{item.urgency}]  {item.title}",
                f"  Category : {item.category}",
            ]
            wrapped = textwrap.wrap(item.description, width=self._PAGE_WIDTH - 14)
            for i, part in enumerate(wrapped):
                prefix = "  Detail  : " if i == 0 else "           "
                lines.append(f"{prefix}{part}")
            lines.append("")
        return lines

    def _disclaimer_section(self, disclaimer: str) -> list:
        lines = self._section_header("Disclaimer")
        wrapped = textwrap.wrap(disclaimer, width=self._PAGE_WIDTH - 4)
        for part in wrapped:
            lines.append(f"  {part}")
        lines.append("")
        return lines

    def _footer(self, report: HealthReport, tmpl) -> list:
        w   = self._PAGE_WIDTH
        sep = "=" * w
        ts  = formatter.format_datetime(report.header.generated_at)
        return [
            sep,
            (tmpl.footer_text or "Aryntra Anveksha").center(w),
            f"  Report generated: {ts}",
            sep,
        ]