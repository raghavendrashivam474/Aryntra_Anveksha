"""
test_schemas.py
---------------
Unit tests for backend.schemas

Verifies that schemas accept valid input, reject invalid input,
and correctly represent domain entity data.
"""

from __future__ import annotations

import pytest

from backend.schemas.patient import PatientCreateSchema, PatientSchema
from backend.schemas.screening import ScreeningSessionCreateSchema, ScreeningSessionSchema
from backend.schemas.question import ScreeningQuestionSchema
from backend.schemas.response import PatientResponseCreateSchema, PatientResponseSchema
from backend.schemas.assessment import RiskAssessmentSchema
from backend.schemas.recommendation import RecommendationSchema
from backend.domain.enums import (
    AnswerType,
    Gender,
    QuestionCategory,
    RecommendationPriority,
    RiskLevel,
    SessionStatus,
)


class TestPatientCreateSchema:

    def test_valid_minimal(self):
        s = PatientCreateSchema(
            full_name="Jane Smith",
            age=34,
            gender=Gender.FEMALE,
        )
        assert s.full_name == "Jane Smith"
        assert s.age == 34

    def test_strips_full_name_whitespace(self):
        s = PatientCreateSchema(
            full_name="  Jane Smith  ",
            age=34,
            gender=Gender.FEMALE,
        )
        assert s.full_name == "Jane Smith"

    def test_empty_full_name_rejected(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            PatientCreateSchema(full_name="", age=34, gender=Gender.FEMALE)

    def test_age_below_zero_rejected(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            PatientCreateSchema(full_name="Jane", age=-1, gender=Gender.FEMALE)

    def test_age_above_150_rejected(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            PatientCreateSchema(full_name="Jane", age=151, gender=Gender.FEMALE)

    def test_optional_email_accepted(self):
        s = PatientCreateSchema(
            full_name="Jane",
            age=34,
            gender=Gender.FEMALE,
            email="jane@example.com",
        )
        assert s.email == "jane@example.com"

    def test_unknown_fields_rejected(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            PatientCreateSchema(
                full_name="Jane",
                age=34,
                gender=Gender.FEMALE,
                unknown_field="oops",
            )


class TestScreeningSessionCreateSchema:

    def test_valid_construction(self):
        s = ScreeningSessionCreateSchema(patient_id="pat_001")
        assert s.patient_id == "pat_001"

    def test_empty_patient_id_rejected(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            ScreeningSessionCreateSchema(patient_id="")

    def test_unknown_fields_rejected(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            ScreeningSessionCreateSchema(patient_id="pat_001", extra="x")


class TestPatientResponseCreateSchema:

    def test_valid_construction(self):
        s = PatientResponseCreateSchema(
            session_id="ses_001",
            question_id="q_001",
            answer="yes",
        )
        assert s.answer == "yes"

    def test_empty_answer_rejected(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            PatientResponseCreateSchema(
                session_id="ses_001",
                question_id="q_001",
                answer="",
            )


class TestDomainToSchemaRoundtrip:
    """
    Verify that domain entity .to_dict() output can be consumed
    by the corresponding output schema.
    """

    def test_patient_to_schema(self):
        from backend.domain.patient import Patient
        patient = Patient(
            id="pat_001",
            full_name="Jane Smith",
            age=34,
            gender="female",
            email="jane@example.com",
        )
        schema = PatientSchema.model_validate(patient.to_dict())
        assert schema.id == "pat_001"
        assert schema.full_name == "Jane Smith"
        assert schema.gender == Gender.FEMALE

    def test_session_to_schema(self):
        from backend.domain.screening import ScreeningSession
        from backend.domain.enums import RiskLevel
        session = ScreeningSession(id="ses_001", patient_id="pat_001")
        session.complete(overall_score=45.0, risk_level=RiskLevel.MEDIUM)
        schema = ScreeningSessionSchema.model_validate(session.to_dict())
        assert schema.id == "ses_001"
        assert schema.status == SessionStatus.COMPLETED
        assert schema.risk_level == RiskLevel.MEDIUM

    def test_assessment_to_schema(self):
        from backend.domain.assessment import RiskAssessment
        assessment = RiskAssessment.create(
            id="asmnt_001",
            session_id="ses_001",
            total_score=75.0,
        )
        schema = RiskAssessmentSchema.model_validate(assessment.to_dict())
        assert schema.risk_level == RiskLevel.HIGH
        assert schema.total_score == 75.0

    def test_recommendation_to_schema(self):
        from backend.domain.recommendation import Recommendation
        rec = Recommendation(
            id="rec_001",
            assessment_id="asmnt_001",
            title="See your GP",
            description="Book an appointment soon.",
            priority=RecommendationPriority.HIGH,
        )
        schema = RecommendationSchema.model_validate(rec.to_dict())
        assert schema.priority == RecommendationPriority.HIGH
        assert schema.title == "See your GP"
