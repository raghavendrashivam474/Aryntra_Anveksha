from __future__ import annotations
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from backend.database.base import Base
from backend.database.models import (
    PatientModel, ScreeningSessionModel, ScreeningQuestionModel,
    PatientResponseModel, RiskAssessmentModel, RecommendationModel,
)
from backend.services.screening_service import ScreeningService

@pytest.fixture(scope="function")
def db_engine():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

@pytest.fixture(scope="function")
def db_session(db_engine) -> Session:
    connection  = db_engine.connect()
    transaction = connection.begin()
    SessionLocal = sessionmaker(bind=connection, autocommit=False, autoflush=False)
    session = SessionLocal()
    yield session
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture(scope="function")
def screening_service(db_session: Session) -> ScreeningService:
    return ScreeningService(db_session)

@pytest.fixture(scope="function")
def test_client(db_session: Session):
    from backend.app import app
    from backend.database.session import get_db
    def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app, raise_server_exceptions=True) as client:
        yield client
    app.dependency_overrides.clear()

@pytest.fixture
def sample_patient(screening_service: ScreeningService):
    return screening_service.create_patient(
        full_name="Jane Smith", age=34, gender="female", email="jane@example.com",
    )

@pytest.fixture
def sample_screening(screening_service: ScreeningService, sample_patient):
    return screening_service.create_screening(patient_id=sample_patient.id)

@pytest.fixture
def seeded_questions(screening_service: ScreeningService):
    return screening_service.get_questions()
