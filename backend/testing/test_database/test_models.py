from __future__ import annotations
import pytest
from sqlalchemy.orm import Session
from backend.database.models import (
    PatientModel, RiskAssessmentModel, RecommendationModel,
    ScreeningQuestionModel, ScreeningSessionModel, PatientResponseModel,
)

class TestPatientModel:
    def test_insert_and_retrieve(self, db_session: Session):
        patient = PatientModel(id="pat_001", full_name="Jane Smith", age=34, gender="female")
        db_session.add(patient)
        db_session.flush()
        retrieved = db_session.get(PatientModel, "pat_001")
        assert retrieved is not None
        assert retrieved.full_name == "Jane Smith"

    def test_optional_fields_nullable(self, db_session: Session):
        patient = PatientModel(id="pat_002", full_name="John Doe", age=45, gender="male")
        db_session.add(patient)
        db_session.flush()
        retrieved = db_session.get(PatientModel, "pat_002")
        assert retrieved.email is None
        assert retrieved.phone_number is None

    def test_cascade_delete_sessions(self, db_session: Session):
        patient = PatientModel(id="pat_003", full_name="Delete Me", age=25, gender="other")
        session = ScreeningSessionModel(id="ses_001", patient_id="pat_003", status="in_progress")
        db_session.add(patient)
        db_session.add(session)
        db_session.flush()
        db_session.delete(patient)
        db_session.flush()
        assert db_session.get(ScreeningSessionModel, "ses_001") is None

class TestScreeningSessionModel:
    def test_insert_and_retrieve(self, db_session: Session):
        patient = PatientModel(id="pat_004", full_name="Test", age=30, gender="male")
        session = ScreeningSessionModel(id="ses_002", patient_id="pat_004", status="in_progress")
        db_session.add(patient)
        db_session.add(session)
        db_session.flush()
        retrieved = db_session.get(ScreeningSessionModel, "ses_002")
        assert retrieved is not None
        assert retrieved.status == "in_progress"
        assert retrieved.overall_score is None

    def test_relationship_to_patient(self, db_session: Session):
        patient = PatientModel(id="pat_005", full_name="Related", age=40, gender="female")
        session = ScreeningSessionModel(id="ses_003", patient_id="pat_005", status="in_progress")
        db_session.add(patient)
        db_session.add(session)
        db_session.flush()
        retrieved = db_session.get(ScreeningSessionModel, "ses_003")
        assert retrieved.patient.full_name == "Related"

class TestScreeningQuestionModel:
    def test_insert_and_retrieve(self, db_session: Session):
        question = ScreeningQuestionModel(
            id="q_001", question="Do you smoke?", category="lifestyle",
            answer_type="yes_no", weight=10.0, required=True, order=1,
        )
        db_session.add(question)
        db_session.flush()
        retrieved = db_session.get(ScreeningQuestionModel, "q_001")
        assert retrieved is not None
        assert retrieved.weight == 10.0
        assert retrieved.options is None

    def test_options_stored_as_json_string(self, db_session: Session):
        import json
        question = ScreeningQuestionModel(
            id="q_002", question="How often?", category="lifestyle",
            answer_type="choice", weight=5.0, required=True, order=2,
            options=json.dumps(["Daily", "Weekly", "Never"]),
        )
        db_session.add(question)
        db_session.flush()
        retrieved = db_session.get(ScreeningQuestionModel, "q_002")
        options = json.loads(retrieved.options)
        assert options == ["Daily", "Weekly", "Never"]

class TestPatientResponseModel:
    def test_insert_and_retrieve(self, db_session: Session):
        patient  = PatientModel(id="pat_006", full_name="Resp Test", age=28, gender="male")
        question = ScreeningQuestionModel(id="q_003", question="Q?", category="general",
                                          answer_type="yes_no", weight=5.0, required=True, order=1)
        session  = ScreeningSessionModel(id="ses_004", patient_id="pat_006", status="in_progress")
        response = PatientResponseModel(id="resp_001", session_id="ses_004",
                                        question_id="q_003", answer="yes", score=5.0)
        db_session.add_all([patient, question, session, response])
        db_session.flush()
        retrieved = db_session.get(PatientResponseModel, "resp_001")
        assert retrieved.answer == "yes"
        assert retrieved.score == 5.0

class TestRiskAssessmentModel:
    def test_insert_and_retrieve(self, db_session: Session):
        patient    = PatientModel(id="pat_007", full_name="Assess", age=50, gender="female")
        session    = ScreeningSessionModel(id="ses_005", patient_id="pat_007", status="completed")
        assessment = RiskAssessmentModel(id="asmnt_001", session_id="ses_005",
                                          total_score=45.0, risk_level="medium")
        db_session.add_all([patient, session, assessment])
        db_session.flush()
        retrieved = db_session.get(RiskAssessmentModel, "asmnt_001")
        assert retrieved.total_score == 45.0
        assert retrieved.risk_level == "medium"

class TestRecommendationModel:
    def test_insert_and_retrieve(self, db_session: Session):
        patient    = PatientModel(id="pat_008", full_name="Rec Test", age=45, gender="male")
        session    = ScreeningSessionModel(id="ses_006", patient_id="pat_008", status="completed")
        assessment = RiskAssessmentModel(id="asmnt_002", session_id="ses_006",
                                          total_score=20.0, risk_level="low")
        rec        = RecommendationModel(id="rec_001", assessment_id="asmnt_002",
                                          title="Stay Healthy", description="Keep it up.", priority="low")
        db_session.add_all([patient, session, assessment, rec])
        db_session.flush()
        retrieved = db_session.get(RecommendationModel, "rec_001")
        assert retrieved.title == "Stay Healthy"
        assert retrieved.priority == "low"

    def test_cascade_delete_with_assessment(self, db_session: Session):
        patient    = PatientModel(id="pat_009", full_name="Cascade", age=35, gender="other")
        session    = ScreeningSessionModel(id="ses_007", patient_id="pat_009", status="completed")
        assessment = RiskAssessmentModel(id="asmnt_003", session_id="ses_007",
                                          total_score=10.0, risk_level="low")
        rec        = RecommendationModel(id="rec_002", assessment_id="asmnt_003",
                                          title="Good", description="Great.", priority="low")
        db_session.add_all([patient, session, assessment, rec])
        db_session.flush()
        db_session.delete(assessment)
        db_session.flush()
        assert db_session.get(RecommendationModel, "rec_002") is None
