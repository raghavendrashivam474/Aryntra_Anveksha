# BT-103 Implementation Report
**Project:** PS25095 - AI Health Screening System
**Milestone:** M3 - Screening Workflow
**Ticket:** BT-103
**Author:** Junior Backend Developer
**Reviewer:** Senior Developer
**Date:** 2026-08-08
**Status:** COMPLETE

---

## 1. Executive Summary

BT-103 transforms the isolated domain entities established in BT-102 into a
fully operational, deterministic health screening application.

Prior to this milestone, the system contained a domain model and schema layer
with no persistence, no business logic, and no API surface. A patient entity
existed but could not be saved. A screening question existed but could not be
loaded. A risk assessment existed but could not be generated.

After this milestone, a user can register as a patient, start a screening
session, answer ten clinical questions, and receive a deterministic risk
assessment with clinical recommendations - entirely through a REST API, with
full persistence, and without any AI involvement.

The implementation added 120 new tests to the existing 495, bringing the total
to 615 passing tests with zero failures.

---

## 2. Milestone Objectives

The formal objectives stated in BT-103 were:

    Create Patient
    -> Start Screening
    -> Load Questions
    -> Submit Answers
    -> Calculate Score
    -> Determine Risk
    -> Generate Recommendations
    -> Return Result

All eight steps are implemented and verified by end-to-end tests.

---

## 3. Architecture Overview

The implementation follows a strict layered architecture:

    REST API (FastAPI routers)
        |
        v
    Service Layer (ScreeningService)
        |
        v
    Repository Layer (6 repositories)
        |
        v
    ORM Models (SQLAlchemy)
        |
        v
    SQLite (development) / PostgreSQL (production)

    Domain Layer <-> Repository boundary (no SQLAlchemy in domain)
    Domain Layer <-> Schema boundary (via .to_dict() + model_validate())

Each layer has a single responsibility. No layer imports from a layer above it.
The domain layer imports nothing from SQLAlchemy. The schema layer imports
nothing from SQLAlchemy. This preserves the architectural boundary established
in BT-102 and ensures BT-104 can introduce AI capabilities by extending the
service layer rather than restructuring any existing layer.

---

## 4. Deliverables

### 4.1 Database Layer

Files created:
    backend/database/base.py
    backend/database/connection.py
    backend/database/models.py
    backend/database/session.py
    backend/database/__init__.py

The database layer uses SQLAlchemy 2.0 with the Mapped/mapped_column API.
Six ORM models were implemented, one per domain entity:

    PatientModel              -> patients table
    ScreeningSessionModel     -> screening_sessions table
    ScreeningQuestionModel    -> screening_questions table
    PatientResponseModel      -> patient_responses table
    RiskAssessmentModel       -> risk_assessments table
    RecommendationModel       -> recommendations table

Cascade delete relationships are configured at the ORM level:
- Deleting a patient cascades to their sessions
- Deleting a session cascades to responses and assessment
- Deleting an assessment cascades to recommendations

The connection module defaults to SQLite for development and testing,
and accepts a DATABASE_URL environment variable for PostgreSQL in production.
No application code needs to change to switch databases.

The session module provides two interfaces:
- get_session(): context manager for service-layer use
- get_db(): FastAPI dependency for request-scoped sessions

### 4.2 Repository Layer

Files created:
    backend/repositories/patient_repository.py
    backend/repositories/screening_repository.py
    backend/repositories/question_repository.py
    backend/repositories/response_repository.py
    backend/repositories/assessment_repository.py
    backend/repositories/recommendation_repository.py
    backend/repositories/__init__.py

Each repository:
- Accepts a SQLAlchemy Session at construction (injected, not created)
- Accepts and returns domain entities exclusively
- Translates between ORM models and domain entities internally
- Exposes a storage-agnostic interface
- Raises ResourceNotFoundError (from the existing exception hierarchy) when
  a requested resource does not exist

The translation boundary is enforced by two static methods on each repository:
    _to_model(entity) -> ORM model
    _to_entity(model) -> domain entity

A critical implementation detail: the ScreeningSession domain entity requires
SessionStatus enum members, not strings. The ORM stores strings. The
_to_entity() method performs the conversion:
    status = SessionStatus(model.status)
    risk_level = RiskLevel(model.risk_level) if model.risk_level else None

This is the correct approach. The domain entity is the authority on what types
its fields must be. The repository is the translator.

### 4.3 Scoring Engine

File created:
    backend/services/scoring.py

The scoring engine is fully deterministic with no external dependencies.
It implements five scoring strategies, one per AnswerType:

    YES_NO   : yes = question.weight, no = 0.0
    SCALE    : (answer / 10) * weight, clamped to [0, weight]
    NUMERIC  : min(answer, weight), floored at 0
    CHOICE   : weight if answer matches first option (case-insensitive), else 0
    TEXT     : always 0.0 (not quantifiable)

Risk classification delegates unconditionally to classify_risk() from the
domain layer. This function was not modified. The scoring engine calls it
exactly as the domain defined it.

### 4.4 Recommendation Engine

File created:
    backend/services/recommendation_engine.py

Static mapping only. No AI. No external calls.

Three risk levels map to three sets of three recommendations each:

    LOW    -> 3 healthy lifestyle recommendations  (priority: LOW)
    MEDIUM -> 3 routine consultation recommendations (priority: MEDIUM)
    HIGH   -> 3 urgent clinical recommendations    (priority: HIGH)

Each recommendation is a fully validated Recommendation domain entity with
a generated unique ID, ensuring the domain invariants are respected at the
point of creation rather than at persistence.

### 4.5 Screening Service

File created:
    backend/services/screening_service.py

The ScreeningService is the sole orchestrator of the business workflow.
It is the only module that coordinates multiple repositories.

Public interface:
    create_patient(full_name, age, gender, email, phone_number) -> Patient
    get_patient(patient_id) -> Patient
    create_screening(patient_id) -> ScreeningSession
    get_screening(session_id) -> ScreeningSession
    get_questions() -> list[ScreeningQuestion]
    submit_response(session_id, question_id, answer) -> PatientResponse
    complete_screening(session_id) -> dict

complete_screening() executes the following sequence atomically within the
caller's session:
    1. Verify session is in progress
    2. Load all submitted responses
    3. Calculate total score
    4. Classify risk level
    5. Call session.complete() on the domain entity
    6. Persist the updated session
    7. Create RiskAssessment via RiskAssessment.create()
    8. Persist the assessment
    9. Generate recommendations via generate_recommendations()
    10. Persist all recommendations
    11. Return the composite result

The service uses _ensure_seed_data() to auto-populate questions on first use.
This is idempotent - calling it multiple times produces exactly one set of
seed data.

### 4.6 REST API

Files created:
    backend/api/health.py    (updated)
    backend/api/patient.py
    backend/api/screening.py
    backend/api/question.py
    backend/api/response.py
    backend/api/__init__.py  (updated)
    backend/app.py

Endpoints implemented:

    GET  /health                       Health check
    POST /patients                     Register patient          -> 201
    GET  /patients/{id}               Retrieve patient          -> 200 / 404
    POST /screenings                   Start session             -> 201 / 404
    GET  /screenings/{id}             Retrieve session          -> 200 / 404
    POST /screenings/{id}/complete    Complete session          -> 200 / 400 / 404
    GET  /questions                    List questions            -> 200
    POST /responses                    Submit answer             -> 201 / 400 / 404

All endpoints use FastAPI dependency injection for the database session.
All responses are serialised through Pydantic schemas.
The domain layer is never exposed directly to the API.

Error handling follows HTTP semantics:
    404 -> ResourceNotFoundError from the exception hierarchy
    400 -> ValueError from domain validation
    422 -> Pydantic validation failure on input schema

### 4.7 Seed Data

The domain seed module (backend/domain/seed.py, existing from BT-102) defines
SCREENING_QUESTIONS - a list of 10 ScreeningQuestion domain entities covering
five clinical categories.

The service layer auto-seeds on first call to get_questions(). The seed
operation checks count() before inserting, making it safe to call repeatedly.

### 4.8 Application Entry Point

File created:
    backend/app.py

The create_app() factory:
- Creates all database tables via Base.metadata.create_all()
- Registers all five routers
- Returns a configured FastAPI instance

The module-level app = create_app() allows uvicorn to serve the application:
    uvicorn backend.app:app --reload

---

## 5. Testing

### 5.1 Test Summary

    Previous total:  495 tests (M1 + M2)
    New tests added: 120 tests (BT-103)
    Final total:     615 tests
    Failures:        0
    Errors:          0
    Duration:        5.01 seconds

All existing 495 tests continue to pass without modification.
The domain layer was not changed.

### 5.2 Test Distribution

    test_database/test_models.py          11 tests
        ORM model insert, retrieve, cascade delete

    test_repository/test_patient_repository.py   14 tests
        Save, update, get_by_id, get_all, exists, delete

    test_repository/test_question_repository.py  10 tests
        Save, save_many, get_all ordering, count, idempotency

    test_service/test_scoring.py          20 tests
        All five answer types, edge cases, total calculation, risk delegation

    test_service/test_recommendation_engine.py   12 tests
        All three risk levels, instance types, IDs, titles, descriptions

    test_service/test_screening_service.py        19 tests
        Full service workflow, error cases, idempotency

    test_api/test_patient_api.py           8 tests
        Create, retrieve, validation errors, 404

    test_api/test_question_api.py          6 tests
        List, count, ordering, idempotency

    test_api/test_response_api.py          5 tests
        Submit, score returned, 404, 422

    test_api/test_screening_api.py        10 tests
        Create, retrieve, complete, 400, 404

    test_api/test_end_to_end.py            3 tests
        Full workflow all-yes, full workflow all-no, health check

### 5.3 End-to-End Test Coverage

Two complete workflow scenarios are verified:

Scenario A - All yes answers:
    POST /patients -> 201
    POST /screenings -> 201, status=in_progress
    GET /questions -> 200, 10 questions
    POST /responses x10 -> 201 each, score populated
    POST /screenings/{id}/complete -> 200
        session.status = completed
        assessment.risk_level in (low, medium, high)
        len(recommendations) > 0

Scenario B - All no answers:
    Same workflow with answer=no for every question
    assessment.total_score == 0.0
    assessment.risk_level == low
    all recommendation priorities == low

Both scenarios pass deterministically on every run.

---

## 6. Technical Decisions

### 6.1 Enum Deserialisation at the Repository Boundary

The domain entity ScreeningSession validates that its status field is a
SessionStatus enum member, not a string. SQLAlchemy stores strings. This
creates a mismatch at the boundary.

Decision: Convert at _to_entity(), not at the domain entity.

The domain entity is correct to enforce enum types. The repository is the
appropriate place to perform the conversion. This keeps domain validation
strict and repository mapping explicit.

    status = SessionStatus(model.status)
    risk_level = RiskLevel(model.risk_level) if model.risk_level else None

### 6.2 Options Field Serialisation

ScreeningQuestion.options is a list[str] or None. SQLAlchemy Text columns
store strings. Options are serialised as JSON strings on write and
deserialised on read:

    json.dumps(entity.options) if entity.options else None  # write
    json.loads(model.options) if model.options else None    # read

This avoids adding a separate table for options while preserving type fidelity
in the domain layer.

### 6.3 Session Scoping

Each request receives its own database session via FastAPI dependency injection.
Tests receive an isolated in-memory SQLite session per test function, with a
nested transaction that rolls back after each test. This ensures test isolation
without requiring database teardown between tests.

### 6.4 File Encoding

PowerShell's Set-Content uses Windows-1252 encoding by default on this system.
All files were written using Python pathlib.Path.write_text(encoding='utf-8')
via a PowerShell here-string script pattern to guarantee UTF-8 encoding across
all created files.

### 6.5 No Modifications to Existing Code

The domain layer (BT-102) was not modified. The exception hierarchy (BT-101)
was not modified. The utility layer (BT-101) was not modified. All existing
tests pass without change.

---

## 7. Deferred Items (Out of Scope for BT-103)

The following were explicitly excluded per the BT-103 specification:

    Authentication and authorisation
    AI / LLM integration
    Ollama provider
    PDF generation
    Email / SMS notifications
    Analytics dashboard
    OCR processing
    Frontend

These remain as later milestone deliverables. The service layer is structured
to support AI extension in BT-104 via the existing decision engine interface
without requiring restructuring of BT-103 components.

---

## 8. Known Items

One ResourceWarning appears during test teardown:

    ResourceWarning: unclosed database in <sqlite3.Connection object>

This is cosmetic. It occurs because SQLite's internal connection object is
not explicitly closed before the engine disposes during test fixture teardown.
It does not affect test correctness or production behaviour. It can be
suppressed with -W ignore::ResourceWarning or addressed by adding explicit
connection.close() calls in the fixture cleanup sequence.

---

## 9. Acceptance Criteria Verification

    [x] Database layer implemented
        SQLAlchemy engine, session, 6 ORM models, declarative base

    [x] Repository layer implemented
        6 repositories, full CRUD, domain entity mapping

    [x] Screening service implemented
        7-step workflow, orchestrates all repositories

    [x] Deterministic scoring operational
        5 answer types, delegates to classify_risk()

    [x] Recommendation generation operational
        Static mapping, 3 risk levels, 3 recommendations each

    [x] REST endpoints implemented
        8 endpoints across 5 routers

    [x] End-to-end workflow functional
        Two complete scenarios tested and passing

    [x] Seed data available
        10 questions, auto-loaded on first request

    [x] Comprehensive tests added
        120 new tests, 615 total

    [x] Existing tests continue passing
        All 495 prior tests pass without modification

---

## 10. Readiness for BT-104

BT-104 (AI Integration) can proceed without restructuring any BT-103 component.

The extension points are:

    ScreeningService.complete_screening()
        The risk classification step can be replaced or augmented with an
        AI provider call. The method signature does not change.

    recommendation_engine.py
        The static catalogue can be replaced with an AI-generated response.
        The generate_recommendations() function signature does not change.

    decision_engine/ (existing from BT-101)
        The AIProviderBase interface is already defined. An Ollama or other
        provider implementation can be registered without changes to the
        Decision Engine routing logic.

The domain layer, repository layer, and API layer require no changes for
BT-104 to proceed.

---

*Report generated: 2026-08-08*
*Test suite: 615 passed, 0 failed, 0 errors in 5.01s*
