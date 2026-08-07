"""
BT-106 | Report Templates
Defines layout configurations for different report types.
No business logic - pure configuration.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class ReportTemplate:
    """Describes the structure of a rendered report."""
    name: str
    title: str
    subtitle: str
    organisation: str
    show_patient_contact: bool
    show_ai_insights: bool
    show_recommendations: bool
    show_disclaimer: bool
    show_footer: bool
    section_order: tuple = field(default_factory=tuple)
    footer_text: Optional[str] = None
    accent_color: str = "#1a56db"


# ---------------------------------------------------------------------------
# Built-in templates
# ---------------------------------------------------------------------------

HEALTH_SCREENING_REPORT = ReportTemplate(
    name="health_screening",
    title="Health Screening Report",
    subtitle="Comprehensive Health Assessment",
    organisation="Aryntra Anveksha",
    show_patient_contact=True,
    show_ai_insights=True,
    show_recommendations=True,
    show_disclaimer=True,
    show_footer=True,
    section_order=(
        "header",
        "patient",
        "screening",
        "assessment",
        "ai_insights",
        "recommendations",
        "disclaimer",
    ),
    footer_text=(
        "Aryntra Anveksha Health Platform  |  "
        "Confidential Patient Report  |  "
        "For clinical use only"
    ),
    accent_color="#1a56db",
)

CORPORATE_REPORT = ReportTemplate(
    name="corporate",
    title="Corporate Health Report",
    subtitle="Workforce Health Assessment",
    organisation="Aryntra Anveksha",
    show_patient_contact=False,
    show_ai_insights=True,
    show_recommendations=True,
    show_disclaimer=True,
    show_footer=True,
    section_order=(
        "header",
        "screening",
        "assessment",
        "ai_insights",
        "recommendations",
        "disclaimer",
    ),
    footer_text="Aryntra Anveksha  |  Corporate Health Programme",
    accent_color="#0e7c4a",
)

GOVERNMENT_REPORT = ReportTemplate(
    name="government",
    title="Public Health Screening Report",
    subtitle="National Health Programme",
    organisation="Aryntra Anveksha",
    show_patient_contact=False,
    show_ai_insights=False,
    show_recommendations=True,
    show_disclaimer=True,
    show_footer=True,
    section_order=(
        "header",
        "patient",
        "screening",
        "assessment",
        "recommendations",
        "disclaimer",
    ),
    footer_text="Aryntra Anveksha  |  Public Health Division",
    accent_color="#c0392b",
)

HOSPITAL_REPORT = ReportTemplate(
    name="hospital",
    title="Clinical Health Assessment Report",
    subtitle="Inpatient / Outpatient Screening",
    organisation="Aryntra Anveksha",
    show_patient_contact=True,
    show_ai_insights=True,
    show_recommendations=True,
    show_disclaimer=True,
    show_footer=True,
    section_order=(
        "header",
        "patient",
        "screening",
        "assessment",
        "ai_insights",
        "recommendations",
        "disclaimer",
    ),
    footer_text="Aryntra Anveksha  |  Clinical Division  |  Confidential",
    accent_color="#6c3483",
)


# ---------------------------------------------------------------------------
# Template registry
# ---------------------------------------------------------------------------

_REGISTRY = {
    t.name: t
    for t in [
        HEALTH_SCREENING_REPORT,
        CORPORATE_REPORT,
        GOVERNMENT_REPORT,
        HOSPITAL_REPORT,
    ]
}


def get_template(name: str = "health_screening") -> ReportTemplate:
    """Return a template by name. Falls back to HEALTH_SCREENING_REPORT."""
    return _REGISTRY.get(name, HEALTH_SCREENING_REPORT)


def list_templates() -> list:
    """Return all registered template names."""
    return list(_REGISTRY.keys())