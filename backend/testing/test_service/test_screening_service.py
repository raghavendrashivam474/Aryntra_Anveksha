from __future__ import annotations
import pytest
from backend.domain.assessment import RiskAssessment
from backend.domain.enums import RiskLevel, SessionStatus
from backend.domain.patient import Patient
from backend.domain.recommendation import Recommendation
from backend.domain.response import PatientResponse
from backend.domain.screening import ScreeningSession
from backend.services.screening_service import ScreeningService
from backend.core.exceptions import ResourceNotFoundError

class TestCreatePatient:
    def test_creates_and_returns_patient(self, screening_service: ScreeningService):
        patient = screening_service.create_patient(full_name="Jane Smith", age=34, gender="female")
        assert isinstance(patient, Patient)
        assert patient.full_name == "Jane Smith"
        assert patient.id.startswith("pat_")

    def test_patient_is_persisted(self, screening_service: ScreeningService):
        patient   = screening_service.create_patient("Alice", 28, "female")
        retrieved = screening_service.get_patient(patient.id)
        assert retrieved.full_name == "Alice"

    def test_with_optional_email(self, screening_service: ScreeningService):
        patient = screening_service.create_patient("Bob", 45, "male", email="bob@example.com")
        assert patient.email == "bob@example.com"

class TestCreateScreening:
    def test_creates_session_for_existing_patient(self, screening_service, sample_patient):
        session = screening_service.create_screening(sample_patient.id)
        assert isinstance(session, ScreeningSession)
        assert session.patient_id == sample_patient.id
        assert session.status == SessionStatus.IN_PROGRESS

    def test_session_id_has_prefix(self, screening_service, sample_patient):
        session = screening_service.create_screening(sample_patient.id)
        assert session.id.startswith("ses_")

    def test_nonexistent_patient_raises(self, screening_service: ScreeningService):
        with pytest.raises(ResourceNotFoundError):
            screening_service.create_screening("does_not_exist")

class TestGetQuestions:
    def test_returns_questions(self, screening_service: ScreeningService):
        assert len(screening_service.get_questions()) > 0

    def test_returns_ten_seed_questions(self, screening_service: ScreeningService):
        assert len(screening_service.get_questions()) == 10

    def test_questions_are_ordered(self, screening_service: ScreeningService):
        questions = screening_service.get_questions()
        orders    = [q.order for q in questions]
        assert orders == sorted(orders)

    def test_seed_is_idempotent(self, screening_service: ScreeningService):
        screening_service.get_questions()
        screening_service.get_questions()
        assert len(screening_service.get_questions()) == 10

class TestSubmitResponse:
    def test_submit_response_returns_scored_entity(self, screening_service, sample_screening, seeded_questions):
        question = seeded_questions[0]
        response = screening_service.submit_response(
            session_id=sample_screening.id, question_id=question.id, answer="yes",
        )
        assert isinstance(response, PatientResponse)
        assert response.score is not None
        assert response.score >= 0.0

    def test_response_id_has_prefix(self, screening_service, sample_screening, seeded_questions):
        response = screening_service.submit_response(
            session_id=sample_screening.id, question_id=seeded_questions[0].id, answer="no",
        )
        assert response.id.startswith("resp_")

    def test_submit_to_nonexistent_session_raises(self, screening_service, seeded_questions):
        with pytest.raises(ResourceNotFoundError):
            screening_service.submit_response(
                session_id="does_not_exist", question_id=seeded_questions[0].id, answer="yes",
            )

class TestCompleteScreening:
    def _submit_all(self, service, session_id, questions, answer="yes"):
        for q in questions:
            service.submit_response(session_id=session_id, question_id=q.id, answer=answer)

    def test_complete_returns_result_dict(self, screening_service, sample_screening, seeded_questions):
        self._submit_all(screening_service, sample_screening.id, seeded_questions)
        result = screening_service.complete_screening(sample_screening.id)
        assert "session" in result
        assert "assessment" in result
        assert "recommendations" in result

    def test_session_status_is_completed(self, screening_service, sample_screening, seeded_questions):
        self._submit_all(screening_service, sample_screening.id, seeded_questions)
        result = screening_service.complete_screening(sample_screening.id)
        assert result["session"].status == SessionStatus.COMPLETED

    def test_assessment_is_risk_assessment(self, screening_service, sample_screening, seeded_questions):
        self._submit_all(screening_service, sample_screening.id, seeded_questions)
        result = screening_service.complete_screening(sample_screening.id)
        assert isinstance(result["assessment"], RiskAssessment)

    def test_recommendations_are_generated(self, screening_service, sample_screening, seeded_questions):
        self._submit_all(screening_service, sample_screening.id, seeded_questions)
        result = screening_service.complete_screening(sample_screening.id)
        assert len(result["recommendations"]) > 0
        for rec in result["recommendations"]:
            assert isinstance(rec, Recommendation)

    def test_complete_twice_raises(self, screening_service, sample_screening, seeded_questions):
        self._submit_all(screening_service, sample_screening.id, seeded_questions)
        screening_service.complete_screening(sample_screening.id)
        with pytest.raises(ValueError):
            screening_service.complete_screening(sample_screening.id)

    def test_no_responses_produces_low_risk(self, screening_service, sample_screening):
        result = screening_service.complete_screening(sample_screening.id)
        assert result["assessment"].total_score == 0.0
        assert result["assessment"].risk_level == RiskLevel.LOW
