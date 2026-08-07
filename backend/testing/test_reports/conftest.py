"""
Shared fixtures for BT-106 report tests.
"""

from __future__ import annotations

from datetime import datetime
from unittest.mock import MagicMock

import pytest


@pytest.fixture
def sample_patient():
    return {
        "id":             "PAT-001",
        "full_name":      "Aisha Patel",
        "date_of_birth":  "1990-06-15",
        "gender":         "female",
        "contact_number": "+44 7700 900123",
        "email":          "aisha.patel@example.com",
    }


@pytest.fixture
def sample_screening():
    return {
        "id":             "SCR-001",
        "patient_id":     "PAT-001",
        "screening_type": "general_health",
        "status":         "COMPLETED",
        "created_at":     datetime(2024, 3, 15, 9, 0, 0),
        "completed_at":   datetime(2024, 3, 15, 9, 14, 0),
    }


@pytest.fixture
def sample_assessment():
    return {
        "id":         "ASS-001",
        "risk_level": "MODERATE",
        "risk_score": 62.5,
        "created_at": datetime(2024, 3, 15, 9, 14, 30),
    }


@pytest.fixture
def sample_ai_result():
    return {
        "id":               "AI-001",
        "risk_level":       "MODERATE",
        "confidence_score": 0.87,
        "summary":          "Patient presents moderate cardiovascular risk factors.",
        "key_findings":     ["Elevated BMI", "Sedentary lifestyle", "Family history noted"],
        "created_at":       datetime(2024, 3, 15, 9, 15, 0),
    }


@pytest.fixture
def sample_recommendations():
    return [
        {
            "id":          "REC-001",
            "priority":    1,
            "category":    "Lifestyle",
            "title":       "Increase Physical Activity",
            "description": "Aim for 30 minutes of moderate exercise five days per week.",
            "urgency":     "SOON",
        },
        {
            "id":          "REC-002",
            "priority":    2,
            "category":    "Nutrition",
            "title":       "Dietary Review",
            "description": "Consult a dietitian to address caloric intake.",
            "urgency":     "ROUTINE",
        },
        {
            "id":          "REC-003",
            "priority":    0,
            "category":    "Medical",
            "title":       "Cardiology Referral",
            "description": "Immediate cardiology consultation recommended.",
            "urgency":     "IMMEDIATE",
        },
    ]


@pytest.fixture
def mock_repos(
    sample_screening,
    sample_patient,
    sample_assessment,
    sample_ai_result,
    sample_recommendations,
):
    screening_repo      = MagicMock()
    patient_repo        = MagicMock()
    assessment_repo     = MagicMock()
    recommendation_repo = MagicMock()
    response_repo       = MagicMock()
    ai_repo             = MagicMock()

    screening_repo.get_by_id.return_value                = sample_screening
    patient_repo.get_by_id.return_value                  = sample_patient
    assessment_repo.get_by_screening_id.return_value     = sample_assessment
    recommendation_repo.get_by_screening_id.return_value = sample_recommendations
    response_repo.get_by_screening_id.return_value       = [1, 2, 3, 4, 5]
    ai_repo.get_by_screening_id.return_value             = sample_ai_result

    return {
        "screening":      screening_repo,
        "patient":        patient_repo,
        "assessment":     assessment_repo,
        "recommendation": recommendation_repo,
        "response":       response_repo,
        "ai":             ai_repo,
    }


@pytest.fixture
def built_report(mock_repos):
    from reports.report_service import ReportService

    service = ReportService(
        screening_repository=mock_repos["screening"],
        patient_repository=mock_repos["patient"],
        assessment_repository=mock_repos["assessment"],
        recommendation_repository=mock_repos["recommendation"],
        response_repository=mock_repos["response"],
        ai_repository=mock_repos["ai"],
    )
    return service.get_report("SCR-001")