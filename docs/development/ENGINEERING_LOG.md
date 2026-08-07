---

# BT-102 — Domain Foundation

**Date:** YYYY-MM-DD  
**Milestone:** M2  
**Ticket:** BT-102  
**Status:** Planned

## Objective

Establish the healthcare domain model for the AI Health Screening System.

This milestone introduces the application's core business entities while remaining completely independent of infrastructure concerns such as databases, REST APIs, and AI inference.

---

## Planned Deliverables

### Domain Layer

- `backend/domain/enums.py`
- `backend/domain/patient.py`
- `backend/domain/screening.py`
- `backend/domain/question.py`
- `backend/domain/response.py`
- `backend/domain/assessment.py`
- `backend/domain/recommendation.py`
- `backend/domain/seed.py`

### Schema Layer

- `backend/schemas/patient.py`
- `backend/schemas/screening.py`
- `backend/schemas/question.py`
- `backend/schemas/response.py`
- `backend/schemas/assessment.py`
- `backend/schemas/recommendation.py`

### Testing

- `backend/testing/test_domain/`

including:

- test_enums.py
- test_patient.py
- test_screening.py
- test_question.py
- test_response.py
- test_assessment.py
- test_recommendation.py
- test_relationships.py
- test_schemas.py

---

## Planned Design Decisions

- Pure Python domain entities
- Strong type annotations throughout
- Enum-based controlled vocabularies
- Entity-level validation
- Complete separation between domain, persistence, and API layers
- Deterministic risk classification using placeholder thresholds

---

## Initial Risk Classification

| Score | Risk Level |
|--------|------------|
| 0–25 | LOW |
| 26–60 | MEDIUM |
| 61+ | HIGH |

These thresholds are engineering placeholders and will be reviewed during later milestones.

---

## Architecture Notes

The domain layer must not depend on:

- FastAPI
- SQLAlchemy
- Database implementation
- AI providers
- REST APIs
- Frontend

Future milestones will build on this foundation:

- BT-103 — Repository Layer & Screening Workflow
- BT-104 — AI Screening Engine
- BT-105 — REST API & Dashboard

---

## Success Criteria

- Complete healthcare domain model implemented.
- All entities validated and strongly typed.
- Entity relationships established.
- Domain layer independent of infrastructure.
- Unit tests added for all domain objects.
- Existing test suite continues to pass.
- Documentation updated.