"""
BT-106 | Report Formatter
Formatting utilities only - zero business logic.
Converts raw domain values into human-readable display strings.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional


# ---------------------------------------------------------------------------
# Age
# ---------------------------------------------------------------------------

def format_age(date_of_birth: Optional[str]) -> str:
    """Return 'NN years' or 'Unknown' when DOB is absent or unparseable."""
    if not date_of_birth:
        return "Unknown"
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            dob = datetime.strptime(date_of_birth, fmt).date()
            today = date.today()
            years = (
                today.year - dob.year
                - ((today.month, today.day) < (dob.month, dob.day))
            )
            return f"{years} years"
        except ValueError:
            continue
    return "Unknown"


# ---------------------------------------------------------------------------
# Risk
# ---------------------------------------------------------------------------

_RISK_LABELS = {
    "LOW":      "Low Risk - No immediate action required",
    "MODERATE": "Moderate Risk - Follow-up recommended",
    "HIGH":     "High Risk - Prompt medical attention advised",
    "CRITICAL": "Critical Risk - Immediate medical attention required",
}


def format_risk_label(risk_level: str) -> str:
    """Return a human-readable risk label for a given risk level string."""
    return _RISK_LABELS.get(risk_level.upper(), f"Unknown Risk Level ({risk_level})")


def format_risk_score(score: float) -> str:
    """Return 'NN.N / 100'."""
    return f"{score:.1f} / 100"


# ---------------------------------------------------------------------------
# Confidence
# ---------------------------------------------------------------------------

def format_confidence(score: float) -> str:
    """Return 'NN.N %' from a 0-1 or 0-100 float."""
    if score <= 1.0:
        score = score * 100
    return f"{score:.1f} %"


# ---------------------------------------------------------------------------
# Dates and Durations
# ---------------------------------------------------------------------------

def format_datetime(dt: Optional[datetime]) -> str:
    """Return 'DD MMM YYYY HH:MM' or 'Not recorded'."""
    if dt is None:
        return "Not recorded"
    return dt.strftime("%d %b %Y %H:%M")


def format_date(dt: Optional[datetime]) -> str:
    """Return 'DD MMM YYYY' or 'Not recorded'."""
    if dt is None:
        return "Not recorded"
    return dt.strftime("%d %b %Y")


def format_duration(start: Optional[datetime], end: Optional[datetime]) -> str:
    """Return 'NN minutes' or 'Unknown'."""
    if start is None or end is None:
        return "Unknown"
    delta = end - start
    minutes = int(delta.total_seconds() // 60)
    if minutes < 1:
        return "Less than 1 minute"
    return f"{minutes} minute{'s' if minutes != 1 else ''}"


# ---------------------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------------------

_URGENCY_ORDER = {
    "IMMEDIATE": 0,
    "SOON":      1,
    "ROUTINE":   2,
}


def sort_recommendations(items: list) -> list:
    """
    Sort recommendation dicts by urgency then priority.
    Expects keys: urgency, priority.
    """
    return sorted(
        items,
        key=lambda r: (
            _URGENCY_ORDER.get(str(r.get("urgency", "ROUTINE")).upper(), 99),
            r.get("priority", 99),
        ),
    )


# ---------------------------------------------------------------------------
# Gender
# ---------------------------------------------------------------------------

def format_gender(gender: Optional[str]) -> str:
    """Capitalise gender or return 'Not specified'."""
    if not gender:
        return "Not specified"
    return gender.strip().capitalize()


# ---------------------------------------------------------------------------
# Screening type
# ---------------------------------------------------------------------------

def format_screening_type(screening_type: Optional[str]) -> str:
    """Title-case the screening type or return 'Standard Screening'."""
    if not screening_type:
        return "Standard Screening"
    return screening_type.replace("_", " ").title()