"""BT-106 | Builder Tests"""

from __future__ import annotations

import uuid
from datetime import datetime

import pytest

from reports import builders
from reports.dto import HealthReport


class TestBuildHeader:
    def test_contains_screening_id(self):
        h = builders.build_header("SCR-999")
        assert h.screening_id == "SCR-999"

    def test_report_id_is_uuid(self):
        h = builders.build_header("SCR-999")
        uuid.UUID(h.report_id)

    def test_default_template(self):
        assert builders.build_header("SCR-999").template_name == "health_screening"

    def test_custom_template(self):
        assert builders.build_header("SCR-999", template_name="hospital").template_name == "hospital"

    def test_generated_at_is_datetime(self):
        assert isinstance(builders.build_header("SCR-999").generated_at, datetime)


class TestBuildPatientSection:
    def test_full_name(self, sample_patient):
        assert builders.build_patient_section(sample_patient).full_name == "Aisha Patel"

    def test_age_display_formatted(self, sample_patient):
        assert "years" in builders.build_patient_section(sample_patient).age_display

    def test_gender_capitalised(self, sample_patient):
        assert builders.build_patient_section(sample_patient).gender == "Female"

    def test_missing_dob_returns_unknown(self):
        p = builders.build_patient_section({"id": "P1", "full_name": "Test", "gender": "male"})
        assert p.age_display == "Unknown"

    def test_missing_email_is_none(self):
        p = builders.build_patient_section({"id": "P1", "full_name": "Test", "gender": "male"})
        assert p.email is None

    def test_dto_is_frozen(self, sample_patient):
        p = builders.build_patient_section(sample_patient)
        with pytest.raises((AttributeError, TypeError)):
            p.full_name = "Changed"


class TestBuildScreeningSection:
    def test_status_uppercase(self, sample_screening):
        assert builders.build_screening_section(sample_screening, 5).status == "COMPLETED"

    def test_response_count(self, sample_screening):
        assert builders.build_screening_section(sample_screening, 10).total_responses == 10

    def test_duration_calculated(self, sample_screening):
        sc = builders.build_screening_section(sample_screening, 5)
        assert "minute" in sc.duration_display

    def test_screening_type_formatted(self, sample_screening):
        sc = builders.build_screening_section(sample_screening, 0)
        assert sc.screening_type == "General Health"


class TestBuildAssessmentSection:
    def test_risk_level(self, sample_assessment):
        assert builders.build_assessment_section(sample_assessment).risk_level == "MODERATE"

    def test_risk_score(self, sample_assessment):
        assert builders.build_assessment_section(sample_assessment).risk_score == 62.5

    def test_risk_score_display_contains_slash(self, sample_assessment):
        assert "/" in builders.build_assessment_section(sample_assessment).risk_score_display

    def test_risk_label_not_empty(self, sample_assessment):
        assert len(builders.build_assessment_section(sample_assessment).risk_label) > 5


class TestBuildAISection:
    def test_returns_none_when_no_ai(self):
        assert builders.build_ai_section(None) is None

    def test_confidence_display(self, sample_ai_result):
        assert "%" in builders.build_ai_section(sample_ai_result).confidence_display

    def test_key_findings_count(self, sample_ai_result):
        assert len(builders.build_ai_section(sample_ai_result).key_findings) == 3

    def test_string_findings_split_to_tuple(self):
        ai_raw = {
            "risk_level": "HIGH", "confidence_score": 0.9,
            "summary": "Test", "key_findings": "Line one\nLine two", "created_at": None,
        }
        assert len(builders.build_ai_section(ai_raw).key_findings) == 2


class TestBuildRecommendationSection:
    def test_total_count(self, sample_recommendations):
        assert builders.build_recommendation_section(sample_recommendations).total_count == 3

    def test_immediate_count(self, sample_recommendations):
        assert builders.build_recommendation_section(sample_recommendations).immediate_count == 1

    def test_immediate_sorted_first(self, sample_recommendations):
        rc = builders.build_recommendation_section(sample_recommendations)
        assert rc.items[0].urgency == "IMMEDIATE"

    def test_empty_recommendations(self):
        rc = builders.build_recommendation_section([])
        assert rc.total_count == 0
        assert rc.items == ()


class TestBuildReport:
    def test_returns_health_report(
        self, sample_screening, sample_patient,
        sample_assessment, sample_ai_result, sample_recommendations,
    ):
        report = builders.build_report(
            screening=sample_screening, patient=sample_patient,
            assessment=sample_assessment, ai_result=sample_ai_result,
            recommendations=sample_recommendations, response_count=5,
        )
        assert isinstance(report, HealthReport)

    def test_report_is_frozen(
        self, sample_screening, sample_patient,
        sample_assessment, sample_ai_result, sample_recommendations,
    ):
        report = builders.build_report(
            screening=sample_screening, patient=sample_patient,
            assessment=sample_assessment, ai_result=sample_ai_result,
            recommendations=sample_recommendations, response_count=5,
        )
        with pytest.raises((AttributeError, TypeError)):
            report.disclaimer = "changed"