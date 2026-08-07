"""
test_relationships.py
---------------------
Integration-style tests verifying domain entity relationships.

These tests do not use a database. They verify that entities
can be correctly linked via their ID references and that the
full domain flow from Patient to Recommendation is coherent.

Domain flow under test:
    Patient → ScreeningSession → ScreeningQuestion → PatientResponse
           → RiskAssessment → Recommendation
"""

from __future__ import annotations

import pytest

from backend.domain.patient import Patient
from backend.domain.screening import ScreeningSession
from backend.domain.question import ScreeningQuestion
from backend.domain.response import PatientResponse
from backend.domain.assessment import RiskAssessment, classify_risk
from backend.domain.recommendation import Recommendation
from backend.domain.enums import (
    AnswerType,
    Gender,
    QuestionCategory,
    RecommendationPriority,
    RiskLevel,
    SessionStatus,
)


class TestFullDomainFlow:
    """
    Simulate a complete screening flow using only domain objects.
    No persistence, no API, no AI.
    """

    def test_patient_to_session_link(self):
        patient = Patient(
            id="pat_001",
            full_name="John Doe",
            age=45,
            gender="male",
        )
        session = ScreeningSession(
            id="ses_001",
            patient_id=patient.id,
        )
        assert session.patient_id == patient.id

    def test_session_to_response_link(self):
        session = ScreeningSession(id="ses_001", patient_id="pat_001")
        question = ScreeningQuestion(
            id="q_001",
            question="Do you smoke?",
            category=QuestionCategory.LIFESTYLE,
            answer_type=AnswerType.YES_NO,
            weight=12.0,
            required=True,
            order=1,
        )
        response = PatientResponse(
            id="resp_001",
            session_id=session.id,
            question_id=question.id,
            answer="yes",
        )
        assert response.session_id == session.id
        assert response.question_id == question.id

    def test_responses_scored_and_session_completed(self):
        session = ScreeningSession(id="ses_001", patient_id="pat_001")

        questions = [
            ScreeningQuestion(
                id="q_001",
                question="Do you smoke?",
                category=QuestionCategory.LIFESTYLE,
                answer_type=AnswerType.YES_NO,
                weight=12.0,
                required=True,
                order=1,
            ),
            ScreeningQuestion(
                id="q_002",
                question="History of heart disease?",
                category=QuestionCategory.CARDIOVASCULAR,
                answer_type=AnswerType.YES_NO,
                weight=20.0,
                required=True,
                order=2,
            ),
        ]

        responses = [
            PatientResponse(
                id="resp_001",
                session_id=session.id,
                question_id=questions[0].id,
                answer="yes",
            ),
            PatientResponse(
                id="resp_002",
                session_id=session.id,
                question_id=questions[1].id,
                answer="no",
            ),
        ]

        # Apply scores (placeholder: yes=weight, no=0)
        responses[0].apply_score(questions[0].weight)  # 12.0
        responses[1].apply_score(0.0)                  # 0.0

        total_score = sum(r.score for r in responses)  # 12.0
        risk_level = classify_risk(total_score)

        session.complete(overall_score=total_score, risk_level=risk_level)

        assert session.is_complete()
        assert session.overall_score == 12.0
        assert session.risk_level == RiskLevel.LOW

    def test_assessment_linked_to_session(self):
        session = ScreeningSession(id="ses_001", patient_id="pat_001")
        session.complete(overall_score=45.0, risk_level=RiskLevel.MEDIUM)

        assessment = RiskAssessment.create(
            id="asmnt_001",
            session_id=session.id,
            total_score=session.overall_score,
        )

        assert assessment.session_id == session.id
        assert assessment.risk_level == RiskLevel.MEDIUM

    def test_recommendation_linked_to_assessment(self):
        assessment = RiskAssessment.create(
            id="asmnt_001",
            session_id="ses_001",
            total_score=45.0,
        )
        recommendation = Recommendation(
            id="rec_001",
            assessment_id=assessment.id,
            title="Consult your GP",
            description="Your results suggest you should see a doctor soon.",
            priority=RecommendationPriority.MEDIUM,
        )
        assert recommendation.assessment_id == assessment.id

    def test_high_risk_flow_produces_urgent_recommendation(self):
        """End-to-end flow producing a HIGH risk assessment and urgent recommendation."""
        patient = Patient(
            id="pat_hd_001",
            full_name="High Risk Patient",
            age=60,
            gender="male",
        )
        session = ScreeningSession(id="ses_hd_001", patient_id=patient.id)

        question = ScreeningQuestion(
            id="q_hd_001",
            question="Have you had a heart attack?",
            category=QuestionCategory.CARDIOVASCULAR,
            answer_type=AnswerType.YES_NO,
            weight=70.0,
            required=True,
            order=1,
        )
        response = PatientResponse(
            id="resp_hd_001",
            session_id=session.id,
            question_id=question.id,
            answer="yes",
        )
        response.apply_score(question.weight)

        total = response.score
        risk = classify_risk(total)
        session.complete(overall_score=total, risk_level=risk)

        assessment = RiskAssessment.create(
            id="asmnt_hd_001",
            session_id=session.id,
            total_score=total,
        )
        recommendation = Recommendation(
            id="rec_hd_001",
            assessment_id=assessment.id,
            title="Seek immediate medical attention",
            description=(
                "Your screening results indicate a high cardiovascular risk. "
                "Please contact emergency services or visit A&E immediately."
            ),
            priority=RecommendationPriority.HIGH,
        )

        assert assessment.is_high_risk()
        assert recommendation.is_urgent()
        assert session.is_complete()
        assert session.risk_level == RiskLevel.HIGH


class TestDomainPackagePublicAPI:
    """Verify the domain package exports everything it promises."""

    def test_patient_importable_from_domain(self):
        from backend.domain import Patient
        assert Patient is not None

    def test_screening_session_importable(self):
        from backend.domain import ScreeningSession
        assert ScreeningSession is not None

    def test_screening_question_importable(self):
        from backend.domain import ScreeningQuestion
        assert ScreeningQuestion is not None

    def test_patient_response_importable(self):
        from backend.domain import PatientResponse
        assert PatientResponse is not None

    def test_risk_assessment_importable(self):
        from backend.domain import RiskAssessment
        assert RiskAssessment is not None

    def test_recommendation_importable(self):
        from backend.domain import Recommendation
        assert Recommendation is not None

    def test_classify_risk_importable(self):
        from backend.domain import classify_risk
        assert callable(classify_risk)

    def test_all_enums_importable(self):
        from backend.domain import (
            Gender, SessionStatus, RiskLevel,
            QuestionCategory, AnswerType, RecommendationPriority,
        )
        assert Gender.MALE is not None
        assert SessionStatus.IN_PROGRESS is not None
        assert RiskLevel.HIGH is not None


class TestSeedData:
    """Verify placeholder question seed data is internally consistent."""

    def test_seed_questions_load_without_error(self):
        from backend.domain.seed import SCREENING_QUESTIONS
        assert len(SCREENING_QUESTIONS) > 0

    def test_all_seed_questions_are_valid(self):
        from backend.domain.seed import SCREENING_QUESTIONS
        for q in SCREENING_QUESTIONS:
            assert q.id
            assert q.question
            assert q.weight >= 0
            assert q.order >= 1

    def test_seed_question_orders_are_unique(self):
        from backend.domain.seed import SCREENING_QUESTIONS
        orders = [q.order for q in SCREENING_QUESTIONS]
        assert len(orders) == len(set(orders)), "Duplicate order values found"

    def test_seed_question_ids_are_unique(self):
        from backend.domain.seed import SCREENING_QUESTIONS
        ids = [q.id for q in SCREENING_QUESTIONS]
        assert len(ids) == len(set(ids)), "Duplicate question IDs found"

    def test_choice_questions_have_options(self):
        from backend.domain.seed import SCREENING_QUESTIONS
        from backend.domain.enums import AnswerType
        for q in SCREENING_QUESTIONS:
            if q.answer_type == AnswerType.CHOICE:
                assert q.options is not None
                assert len(q.options) > 0
