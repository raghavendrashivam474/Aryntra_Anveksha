# AI Health Screening System

> AI-powered preventive health screening platform built for **Smart India Hackathon (SIH) 2025 — Problem Statement PS25095**.

The AI Health Screening System is a production-oriented backend application that enables users to complete preventive health screenings through an intelligent questionnaire and receive deterministic health assessments enhanced with AI-generated explanations and personalized recommendations.

Built on top of the **Aryntra Starter** engineering framework, the project provides a modular, testable, and extensible architecture that separates healthcare domain logic from reusable engineering infrastructure.

---

# Vision

Build an AI-assisted preventive health screening platform that is reliable, explainable, and extensible while maintaining deterministic decision-making as the foundation.

---

# Current Version

**v0.4.0 — AI Screening Engine**

---

# Current Status

## Sprint 1 — Core Backend Complete

### Engineering Foundation

- ✅ Configuration Framework
- ✅ Logging Framework
- ✅ Exception Framework
- ✅ Constants Framework
- ✅ Utility Library
- ✅ Testing Infrastructure

### Healthcare Domain

- ✅ Patient Management
- ✅ Screening Sessions
- ✅ Screening Questions
- ✅ Patient Responses
- ✅ Risk Assessment
- ✅ Recommendations

### Screening Workflow

- ✅ Database Layer
- ✅ Repository Layer
- ✅ Service Layer
- ✅ REST API
- ✅ Deterministic Scoring Engine
- ✅ Recommendation Engine

### Artificial Intelligence

- ✅ AI Provider Abstraction
- ✅ Ollama Provider
- ✅ OpenAI Provider
- ✅ Mock Provider
- ✅ Prompt Builder
- ✅ AI Response Parser
- ✅ AI Recommendation Engine
- ✅ Deterministic Fallback Mechanism

---

# Features

## Patient Management

- Patient registration
- Patient profile management
- Screening history

## Health Screening

- Structured questionnaire
- Deterministic scoring
- Risk classification
- Screening completion workflow

## AI Assistance

- AI-generated assessment summaries
- Personalized recommendations
- Provider-agnostic architecture
- Graceful fallback to deterministic recommendations

## Backend Architecture

- Clean Architecture
- Repository Pattern
- Service Layer
- SQLAlchemy ORM
- Provider Factory Pattern

---

# Technology Foundation

This project is built on **Aryntra Starter**, providing:

- Configuration
- Logging
- Exceptions
- Constants
- Utilities
- Engineering Standards
- Testing Infrastructure

---

# Quality

```
707 Passing Tests

0 Failures

0 Regressions
```

---

# Project Structure

```text
backend/
│
├── api/
├── core/
├── database/
├── decision_engine/
├── domain/
├── repositories/
├── schemas/
├── services/
└── testing/

docs/
├── architecture/
├── development/
└── planning/
```

---

# Roadmap

## Phase 1 — Core Backend

- ✅ M1 — Project Bootstrap
- ✅ M2 — Domain Foundation
- ✅ M3 — Screening Workflow
- ✅ M4 — AI Screening Engine

## Phase 2 — Product Development

- ⏳ M5 — Health Dashboard & User Experience
- ⏳ M6 — Reports & Export
- ⏳ M7 — Production Readiness & Security
- ⏳ M8 — Advanced AI Enhancements
- ⏳ M9 — Deployment & Demo Preparation
- ⏳ M10 — Internal SIH Release

---

# Engineering Highlights

- Modular architecture
- Provider-independent AI integration
- Deterministic rule-based baseline
- AI augmentation with graceful fallback
- Comprehensive automated testing
- Capability-oriented Git history
- Detailed implementation reports for every milestone

---

# Documentation

The repository includes:

- Architecture Documentation
- Domain Model
- Engineering Log
- Sprint Reports
- BT-101 Implementation Report
- BT-102 Implementation Report
- BT-103 Implementation Report
- BT-104 Implementation Report

---

# Built With

- Python 3
- FastAPI
- SQLAlchemy
- Pydantic
- Pytest
- Ollama
- OpenAI SDK

---

# License

See the `LICENSE` file.