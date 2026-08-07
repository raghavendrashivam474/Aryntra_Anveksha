from __future__ import annotations
from sqlalchemy.orm import Session
from backend.domain.assessment import RiskAssessment
from backend.domain.patient import Patient
from backend.domain.response import PatientResponse
from backend.domain.screening import ScreeningSession
from backend.domain.seed import SCREENING_QUESTIONS
from backend.repositories.assessment_repository import AssessmentRepository
from backend.repositories.patient_repository import PatientRepository
from backend.repositories.question_repository import QuestionRepository
from backend.repositories.recommendation_repository import RecommendationRepository
from backend.repositories.response_repository import ResponseRepository
from backend.repositories.screening_repository import ScreeningRepository
from backend.services.recommendation_engine import generate_recommendations
from backend.services.scoring import calculate_total_score, determine_risk, score_response
from backend.utils.helpers import generate_id
from backend.core.exceptions import ResourceNotFoundError

class ScreeningService:
    def __init__(self, session: Session) -> None:
        self._session         = session
        self._patients        = PatientRepository(session)
        self._screenings      = ScreeningRepository(session)
        self._questions       = QuestionRepository(session)
        self._responses       = ResponseRepository(session)
        self._assessments     = AssessmentRepository(session)
        self._recommendations = RecommendationRepository(session)

    def create_patient(
        self,
        full_name: str,
        age: int,
        gender: str,
        email: str | None = None,
        phone_number: str | None = None,
    ) -> Patient:
        patient = Patient(
            id=generate_id("pat"),
            full_name=full_name,
            age=age,
            gender=gender,
            email=email,
            phone_number=phone_number,
        )
        return self._patients.save(patient)

    def get_patient(self, patient_id: str) -> Patient:
        return self._patients.get_by_id(patient_id)

    def create_screening(self, patient_id: str) -> ScreeningSession:
        if not self._patients.exists(patient_id):
            raise ResourceNotFoundError(resource_type="patient", resource_id=patient_id)
        session = ScreeningSession(id=generate_id("ses"), patient_id=patient_id)
        return self._screenings.save(session)

    def get_screening(self, session_id: str) -> ScreeningSession:
        return self._screenings.get_by_id(session_id)

    def get_questions(self) -> list:
        self._ensure_seed_data()
        return self._questions.get_all()

    def _ensure_seed_data(self) -> None:
        if self._questions.count() == 0:
            self._questions.save_many(SCREENING_QUESTIONS)

    def submit_response(self, session_id: str, question_id: str, answer: str) -> PatientResponse:
        screening = self._screenings.get_by_id(session_id)
        if not screening.is_in_progress():
            raise ValueError(
                f"Cannot submit response - session '{session_id}' "
                f"is not in progress (status: {screening.status})."
            )
        question = self._questions.get_by_id(question_id)
        response = PatientResponse(
            id=generate_id("resp"),
            session_id=session_id,
            question_id=question_id,
            answer=answer,
        )
        computed_score = score_response(response, question)
        response.apply_score(computed_score)
        return self._responses.save(response)

    def complete_screening(self, session_id: str) -> dict:
        screening = self._screenings.get_by_id(session_id)
        if not screening.is_in_progress():
            raise ValueError(
                f"Cannot complete session '{session_id}' - "
                f"status is '{screening.status}', expected 'in_progress'."
            )
        responses    = self._responses.get_by_session_id(session_id)
        total_score  = calculate_total_score(responses)
        risk_level   = determine_risk(total_score)
        screening.complete(overall_score=total_score, risk_level=risk_level)
        saved_screening  = self._screenings.save(screening)
        assessment = RiskAssessment.create(
            id=generate_id("asmnt"),
            session_id=session_id,
            total_score=total_score,
        )
        saved_assessment     = self._assessments.save(assessment)
        recommendations      = generate_recommendations(saved_assessment.id, risk_level)
        saved_recommendations = self._recommendations.save_many(recommendations)
        return {
            "session":         saved_screening,
            "assessment":      saved_assessment,
            "recommendations": saved_recommendations,
        }
