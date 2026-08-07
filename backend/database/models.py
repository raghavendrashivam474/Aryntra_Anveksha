from __future__ import annotations
from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.database.base import Base

def _now() -> datetime:
    return datetime.now(timezone.utc)

class PatientModel(Base):
    __tablename__ = "patients"
    id:           Mapped[str]        = mapped_column(String(64),  primary_key=True)
    full_name:    Mapped[str]        = mapped_column(String(200), nullable=False)
    age:          Mapped[int]        = mapped_column(Integer,     nullable=False)
    gender:       Mapped[str]        = mapped_column(String(32),  nullable=False)
    phone_number: Mapped[str | None] = mapped_column(String(32),  nullable=True)
    email:        Mapped[str | None] = mapped_column(String(254), nullable=True)
    created_at:   Mapped[datetime]   = mapped_column(DateTime(timezone=True), default=_now)
    updated_at:   Mapped[datetime]   = mapped_column(DateTime(timezone=True), default=_now, onupdate=_now)
    sessions: Mapped[list["ScreeningSessionModel"]] = relationship(
        "ScreeningSessionModel", back_populates="patient", cascade="all, delete-orphan",
    )
    def __repr__(self) -> str:
        return f"<PatientModel id={self.id!r} full_name={self.full_name!r}>"

class ScreeningSessionModel(Base):
    __tablename__ = "screening_sessions"
    id:            Mapped[str]            = mapped_column(String(64), primary_key=True)
    patient_id:    Mapped[str]            = mapped_column(String(64), ForeignKey("patients.id"), nullable=False)
    started_at:    Mapped[datetime]       = mapped_column(DateTime(timezone=True), default=_now)
    completed_at:  Mapped[datetime | None]= mapped_column(DateTime(timezone=True), nullable=True)
    status:        Mapped[str]            = mapped_column(String(32), nullable=False, default="in_progress")
    overall_score: Mapped[float | None]   = mapped_column(Float,      nullable=True)
    risk_level:    Mapped[str | None]     = mapped_column(String(32), nullable=True)
    patient:   Mapped["PatientModel"] = relationship("PatientModel", back_populates="sessions")
    responses: Mapped[list["PatientResponseModel"]] = relationship(
        "PatientResponseModel", back_populates="session", cascade="all, delete-orphan",
    )
    assessment: Mapped["RiskAssessmentModel | None"] = relationship(
        "RiskAssessmentModel", back_populates="session", uselist=False, cascade="all, delete-orphan",
    )
    def __repr__(self) -> str:
        return f"<ScreeningSessionModel id={self.id!r} status={self.status!r}>"

class ScreeningQuestionModel(Base):
    __tablename__ = "screening_questions"
    id:          Mapped[str]       = mapped_column(String(64),   primary_key=True)
    question:    Mapped[str]       = mapped_column(String(1000), nullable=False)
    category:    Mapped[str]       = mapped_column(String(64),   nullable=False)
    answer_type: Mapped[str]       = mapped_column(String(32),   nullable=False)
    weight:      Mapped[float]     = mapped_column(Float,        nullable=False)
    required:    Mapped[bool]      = mapped_column(Boolean,      nullable=False, default=True)
    order:       Mapped[int]       = mapped_column(Integer,      nullable=False)
    options:     Mapped[str | None]= mapped_column(Text,         nullable=True)
    def __repr__(self) -> str:
        return f"<ScreeningQuestionModel id={self.id!r} order={self.order!r}>"

class PatientResponseModel(Base):
    __tablename__ = "patient_responses"
    id:          Mapped[str]        = mapped_column(String(64), primary_key=True)
    session_id:  Mapped[str]        = mapped_column(String(64), ForeignKey("screening_sessions.id"), nullable=False)
    question_id: Mapped[str]        = mapped_column(String(64), ForeignKey("screening_questions.id"), nullable=False)
    answer:      Mapped[str]        = mapped_column(Text,       nullable=False)
    score:       Mapped[float | None]= mapped_column(Float,     nullable=True)
    session:  Mapped["ScreeningSessionModel"]  = relationship("ScreeningSessionModel", back_populates="responses")
    question: Mapped["ScreeningQuestionModel"] = relationship("ScreeningQuestionModel")
    def __repr__(self) -> str:
        return f"<PatientResponseModel id={self.id!r} answer={self.answer!r}>"

class RiskAssessmentModel(Base):
    __tablename__ = "risk_assessments"
    id:           Mapped[str]      = mapped_column(String(64), primary_key=True)
    session_id:   Mapped[str]      = mapped_column(String(64), ForeignKey("screening_sessions.id"), nullable=False)
    total_score:  Mapped[float]    = mapped_column(Float,      nullable=False)
    risk_level:   Mapped[str]      = mapped_column(String(32), nullable=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    session: Mapped["ScreeningSessionModel"] = relationship("ScreeningSessionModel", back_populates="assessment")
    recommendations: Mapped[list["RecommendationModel"]] = relationship(
        "RecommendationModel", back_populates="assessment", cascade="all, delete-orphan",
    )
    def __repr__(self) -> str:
        return f"<RiskAssessmentModel id={self.id!r} risk_level={self.risk_level!r}>"

class RecommendationModel(Base):
    __tablename__ = "recommendations"
    id:            Mapped[str] = mapped_column(String(64),  primary_key=True)
    assessment_id: Mapped[str] = mapped_column(String(64),  ForeignKey("risk_assessments.id"), nullable=False)
    title:         Mapped[str] = mapped_column(String(200), nullable=False)
    description:   Mapped[str] = mapped_column(Text,        nullable=False)
    priority:      Mapped[str] = mapped_column(String(32),  nullable=False)
    assessment: Mapped["RiskAssessmentModel"] = relationship("RiskAssessmentModel", back_populates="recommendations")
    def __repr__(self) -> str:
        return f"<RecommendationModel id={self.id!r} priority={self.priority!r}>"
