"""
BT-106 | Report DTOs
Immutable data transfer objects for the reporting layer.
All fields are read-only snapshots - no business logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ReportHeader:
    """Top-level report metadata."""
    report_id: str
    screening_id: str
    generated_at: datetime
    report_version: str = "1.0"
    template_name: str = "health_screening"


# ---------------------------------------------------------------------------
# Patient
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PatientInformation:
    """Demographic snapshot at report generation time."""
    patient_id: str
    full_name: str
    date_of_birth: Optional[str]
    age_display: str
    gender: str
    contact_number: Optional[str]
    email: Optional[str]


# ---------------------------------------------------------------------------
# Screening
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ScreeningSummary:
    """Screening metadata included in the report."""
    screening_id: str
    screening_type: str
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    duration_display: str
    total_responses: int


# ---------------------------------------------------------------------------
# Assessment
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AssessmentSummary:
    """Risk assessment snapshot."""
    assessment_id: str
    risk_level: str
    risk_score: float
    risk_score_display: str
    risk_label: str
    assessed_at: Optional[datetime]


# ---------------------------------------------------------------------------
# AI Insights
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AIInsights:
    """AI health analysis snapshot."""
    ai_risk_level: str
    confidence_score: float
    confidence_display: str
    summary: str
    key_findings: tuple
    analysed_at: Optional[datetime]


# ---------------------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RecommendationItem:
    """Single recommendation entry."""
    priority: int
    category: str
    title: str
    description: str
    urgency: str


@dataclass(frozen=True)
class RecommendationSection:
    """All recommendations for this screening."""
    total_count: int
    immediate_count: int
    items: tuple = field(default_factory=tuple)


# ---------------------------------------------------------------------------
# Root Report
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class HealthReport:
    """
    Complete health screening report.
    Produced by ReportService, consumed by exporters.
    """
    header: ReportHeader
    patient: PatientInformation
    screening: ScreeningSummary
    assessment: AssessmentSummary
    ai_insights: Optional[AIInsights]
    recommendations: RecommendationSection
    disclaimer: str = (
        "This report is generated for informational purposes only "
        "and does not constitute medical advice. "
        "Consult a qualified healthcare professional before making "
        "any health-related decisions."
    )