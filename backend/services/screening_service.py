"""
backend/services/screening_service.py

Core screening workflow service.

M7 change:
    complete_screening() now returns an enriched dict that contains
    the original session/assessment/recommendations keys (backward
    compatible with existing tests) PLUS a combined_result key that
    carries the full CombinedScreeningResult with AI health insights.

    The deterministic engine is unchanged and remains the source of truth.
    AI augmentation is additive — failure falls back gracefully.

M8 change:
    Audit events are recorded for every major workflow step.
    Audit failure never propagates — the workflow always completes.
    AuditService is injected via _make_audit() to keep the constructor
    signature unchanged (backward compatible with all existing tests).
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from backend.audit.enums import AuditAction, AuditActorType, AuditOutcome, AuditResourceType
from backend.audit.repository import AuditRepository
from backend.audit.service import AuditService
from backend.decision_engine.prompts import ResponseContext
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
from backend.services.screening_service_ai_mixin import build_combined_result
from backend.utils.helpers import generate_id
from backend.core.exceptions import ResourceNotFoundError

_SYSTEM_ACTOR_ID = "screening-service"


class ScreeningService:
    def __init__(self, session: Session) -> None:
        self._session         = session
        self._patients        = PatientRepository(session)
        self._screenings      = ScreeningRepository(session)
        self._questions       = QuestionRepository(session)
        self._responses       = ResponseRepository(session)
        self._assessments     = AssessmentRepository(session)
        self._recommendations = RecommendationRepository(session)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _make_audit(self) -> AuditService:
        """Build an AuditService bound to the current session."""
        return AuditService(AuditRepository(self._session))

    # ------------------------------------------------------------------
    # Patient workflow
    # ------------------------------------------------------------------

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
        saved = self._patients.save(patient)
        self._make_audit().record(
            action=AuditAction.PATIENT_CREATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id=_SYSTEM_ACTOR_ID,
            resource_type=AuditResourceType.PATIENT,
            resource_id=saved.id,
            outcome=AuditOutcome.SUCCESS,
            metadata={"full_name": saved.full_name, "age": saved.age, "gender": saved.gender},
        )
        return saved

    def get_patient(self, patient_id: str) -> Patient:
        patient = self._patients.get_by_id(patient_id)
        self._make_audit().record(
            action=AuditAction.PATIENT_VIEWED,
            actor_type=AuditActorType.SYSTEM,
            actor_id=_SYSTEM_ACTOR_ID,
            resource_type=AuditResourceType.PATIENT,
            resource_id=patient_id,
            outcome=AuditOutcome.SUCCESS,
        )
        return patient

    # ------------------------------------------------------------------
    # Screening workflow
    # ------------------------------------------------------------------

    def create_screening(self, patient_id: str) -> ScreeningSession:
        if not self._patients.exists(patient_id):
            raise ResourceNotFoundError(
                resource_type="patient", resource_id=patient_id
            )
        session = ScreeningSession(
            id=generate_id("ses"), patient_id=patient_id
        )
        saved = self._screenings.save(session)
        self._make_audit().record(
            action=AuditAction.SCREENING_CREATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id=_SYSTEM_ACTOR_ID,
            resource_type=AuditResourceType.SCREENING,
            resource_id=saved.id,
            outcome=AuditOutcome.SUCCESS,
            metadata={"patient_id": patient_id},
        )
        return saved

    def get_screening(self, session_id: str) -> ScreeningSession:
        return self._screenings.get_by_id(session_id)

    def get_questions(self) -> list:
        self._ensure_seed_data()
        return self._questions.get_all()

    def _ensure_seed_data(self) -> None:
        if self._questions.count() == 0:
            self._questions.save_many(SCREENING_QUESTIONS)

    def submit_response(
        self, session_id: str, question_id: str, answer: str
    ) -> PatientResponse:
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
        saved = self._responses.save(response)
        self._make_audit().record(
            action=AuditAction.RESPONSE_SUBMITTED,
            actor_type=AuditActorType.SYSTEM,
            actor_id=_SYSTEM_ACTOR_ID,
            resource_type=AuditResourceType.SCREENING,
            resource_id=session_id,
            outcome=AuditOutcome.SUCCESS,
            metadata={"question_id": question_id, "score": saved.score},
        )
        return saved

    def complete_screening(self, session_id: str) -> dict:
        """
        Complete a screening session.

        Returns a dict with keys:
            session         — saved ScreeningSession (status=COMPLETED)
            assessment      — saved RiskAssessment
            recommendations — list of saved Recommendation objects
            combined_result — CombinedScreeningResult with AI insights (M7)

        The first three keys preserve full backward compatibility.
        The combined_result key is the M7 addition used by the API.

        AI failure never fails the screening — combined_result will
        contain AIHealthInsights.unavailable() as a safe fallback.
        """
        audit = self._make_audit()

        # 1. Validate
        screening = self._screenings.get_by_id(session_id)
        if not screening.is_in_progress():
            raise ValueError(
                f"Cannot complete session '{session_id}' - "
                f"status is '{screening.status}', expected 'in_progress'."
            )

        # 2. Deterministic scoring
        responses   = self._responses.get_by_session_id(session_id)
        total_score = calculate_total_score(responses)
        risk_level  = determine_risk(total_score)

        # 3. Persist screening state
        screening.complete(overall_score=total_score, risk_level=risk_level)
        saved_screening = self._screenings.save(screening)

        # 4. Persist assessment
        assessment = RiskAssessment.create(
            id=generate_id("asmnt"),
            session_id=session_id,
            total_score=total_score,
        )
        saved_assessment = self._assessments.save(assessment)

        # 5. Persist deterministic recommendations
        recommendations       = generate_recommendations(
            saved_assessment.id, risk_level
        )
        saved_recommendations = self._recommendations.save_many(recommendations)

        # 6. Build recommendation texts for AI merger
        det_rec_texts = [r.description for r in saved_recommendations]

        # 7. Build response contexts for AI prompt
        patient = self._patients.get_by_id(saved_screening.patient_id)
        response_contexts = [
            ResponseContext(
                question_text=str(r.question_id),
                answer_value=r.answer,
            )
            for r in responses
        ]

        # 8. AI augmentation — failure returns safe fallback, never raises
        risk_level_str = (
            risk_level.value if hasattr(risk_level, "value") else str(risk_level)
        )
        combined = build_combined_result(
            screening_id=session_id,
            patient_id=saved_screening.patient_id,
            deterministic_score=total_score,
            deterministic_risk_level=risk_level_str,
            deterministic_recommendations=det_rec_texts,
            response_contexts=response_contexts,
            patient_age=getattr(patient, "age", None),
            patient_gender=getattr(patient, "gender", None),
        )

        # 9. Audit — screening completed
        audit.record(
            action=AuditAction.SCREENING_COMPLETED,
            actor_type=AuditActorType.SYSTEM,
            actor_id=_SYSTEM_ACTOR_ID,
            resource_type=AuditResourceType.SCREENING,
            resource_id=session_id,
            outcome=AuditOutcome.SUCCESS,
            correlation_id=session_id,
            metadata={
                "risk_level":   risk_level_str,
                "total_score":  total_score,
                "patient_id":   saved_screening.patient_id,
            },
        )

        # 10. Audit — deterministic assessment
        audit.record(
            action=AuditAction.ASSESSMENT_GENERATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id=_SYSTEM_ACTOR_ID,
            resource_type=AuditResourceType.ASSESSMENT,
            resource_id=saved_assessment.id,
            outcome=AuditOutcome.SUCCESS,
            correlation_id=session_id,
            metadata={
                "risk_level":  risk_level_str,
                "total_score": total_score,
            },
        )

        # 11. Audit — recommendations
        audit.record(
            action=AuditAction.RECOMMENDATIONS_GENERATED,
            actor_type=AuditActorType.SYSTEM,
            actor_id=_SYSTEM_ACTOR_ID,
            resource_type=AuditResourceType.ASSESSMENT,
            resource_id=saved_assessment.id,
            outcome=AuditOutcome.SUCCESS,
            correlation_id=session_id,
            metadata={"count": len(saved_recommendations)},
        )

        # 12. Audit — AI result
        ai_assessment = combined.ai_assessment
        if combined.ai_enhanced:
            audit.record(
                action=AuditAction.AI_ASSESSMENT_GENERATED,
                actor_type=AuditActorType.AI_PROVIDER,
                actor_id=ai_assessment.ai_provider or "unknown",
                resource_type=AuditResourceType.SCREENING,
                resource_id=session_id,
                outcome=AuditOutcome.SUCCESS,
                correlation_id=session_id,
                metadata={
                    "provider":      ai_assessment.ai_provider,
                    "model":         ai_assessment.ai_model,
                    "confidence":    ai_assessment.ai_confidence,
                    "prompt_version": getattr(ai_assessment, "prompt_version", None),
                    "fallback_used": False,
                },
            )
        else:
            audit.record(
                action=AuditAction.AI_ASSESSMENT_FAILED,
                actor_type=AuditActorType.SYSTEM,
                actor_id=_SYSTEM_ACTOR_ID,
                resource_type=AuditResourceType.SCREENING,
                resource_id=session_id,
                outcome=AuditOutcome.PARTIAL,
                correlation_id=session_id,
                metadata={"fallback_used": True},
            )

        return {
            "session":         saved_screening,
            "assessment":      saved_assessment,
            "recommendations": saved_recommendations,
            "combined_result": combined,
        }


    def get_screening_results(self, session_id: str) -> dict | None:
        """
        Read a completed screening result from the database.

        Pure read — no computation, no AI calls, no side effects.
        Returns None if the session does not exist or is not completed.

        The returned dict contains:
            session_id, patient_id, completed_at,
            deterministic_assessment { risk_level, score },
            recommendations [ { text, source, priority } ]

        AI data is NOT returned — it was ephemeral at completion time.
        The frontend handles this gracefully via the ai_enhanced flag.
        """
        try:
            session = self._screenings.get_by_id(session_id)
        except Exception:
            return None

        if not session.is_complete():
            return None

        try:
            assessment = self._assessments.get_by_session_id(session_id)
            recommendations = self._recommendations.get_by_assessment_id(
                assessment.id
            )
        except Exception:
            return None

        return {
            "session_id": session_id,
            "patient_id": session.patient_id,
            "completed_at": session.completed_at,
            "deterministic_assessment": {
                "risk_level": assessment.risk_level.value,
                "score": assessment.total_score,
            },
            "recommendations": [
                {
                    "text": r.description,
                    "source": "deterministic",
                    "priority": (
                        1 if r.priority.value == "high"
                        else 2 if r.priority.value == "medium"
                        else 3
                    ),
                }
                for r in recommendations
            ],
        }
