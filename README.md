# Aryntra Anveksha

> AI-powered preventive health screening platform built for **Smart India Hackathon (SIH) 2025 — Problem Statement PS25095**.

Aryntra Anveksha is a production-oriented backend platform that enables users to complete preventive health screenings through an intelligent questionnaire and receive deterministic health assessments enhanced with AI-generated explanations and personalized recommendations.

Built on top of the **Aryntra Starter** engineering framework, Anveksha provides a modular, testable, and extensible architecture that separates healthcare domain logic from reusable engineering infrastructure.

---

## Vision

Build an AI-assisted preventive health screening platform that is **reliable, explainable, and extensible**, while maintaining deterministic decision-making as the foundation.

---

## Release & Development Status

### Latest Tagged Release

**v0.6.0**

### Current Development State

**M8 — Audit & Compliance**

The project has completed its initial M1–M8 engineering baseline, covering the core healthcare domain, screening workflow, AI capabilities, analytics, reporting, advanced AI safety, and audit infrastructure.

---

## Current Capabilities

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
- ✅ Structured Health Insights
- ✅ AI Safety Validation

### Analytics & Reporting

- ✅ Health Dashboard & Analytics
- ✅ KPI and statistical analytics
- ✅ Trend analysis
- ✅ Chart-ready datasets
- ✅ Health report generation
- ✅ Report export infrastructure

### Audit & Compliance

- ✅ Audit domain events
- ✅ Persistent audit records
- ✅ Audit repository
- ✅ Audit service
- ✅ Read-only audit API
- ✅ Screening audit instrumentation
- ✅ AI success/failure/fallback auditing

---

# Features

## Patient Management

- Patient registration
- Patient profile management
- Screening history

## Health Screening

- Structured health questionnaire
- Deterministic scoring
- Risk classification
- Screening completion workflow

## AI Assistance

- AI-generated assessment summaries
- Structured health insights
- Personalized recommendations
- Provider-agnostic AI architecture
- Safety validation
- Graceful fallback to deterministic recommendations

## Analytics & Reporting

- Health screening analytics
- Dashboard KPIs
- Statistical distributions
- Screening trends
- Chart-ready datasets
- Structured health reports
- Report export capabilities

## Auditability

- Immutable audit events
- Screening activity traceability
- AI outcome tracking
- AI failure and fallback tracking
- Read-only audit inspection

## Backend Architecture

- Clean Architecture
- Repository Pattern
- Service Layer
- SQLAlchemy ORM
- Provider Factory Pattern
- Modular domain and infrastructure boundaries

---

# Technology Foundation

Aryntra Anveksha is built on **Aryntra Starter**, providing reusable engineering capabilities including:

- Configuration
- Logging
- Exception handling
- Constants
- Utility libraries
- Engineering standards
- Testing infrastructure

This allows the project to focus on healthcare-specific capabilities while reusing established engineering foundations.

---

# Quality

```text
1126 Passing Tests
0 Failures
````

The current backend test suite covers the engineering foundation, healthcare domain, screening workflow, AI capabilities, analytics, reporting, and audit infrastructure.

---

# Architecture

The current backend follows a layered architecture with deterministic decision-making at its core:

```text
                         Aryntra Anveksha
                                │
              ┌─────────────────┴─────────────────┐
              │                                   │
       Engineering Foundation              Healthcare Domain
              │                                   │
              └─────────────────┬─────────────────┘
                                │
                       Screening Workflow
                                │
                 ┌──────────────┴──────────────┐
                 │                             │
          Deterministic Engine             AI Engine
                 │                             │
                 └──────────────┬──────────────┘
                                │
                       Combined Assessment
                                │
                 ┌──────────────┼──────────────┐
                 │              │              │
             Analytics       Reports         Audit
                 │              │              │
                 └──────────────┴──────────────┘
                                │
                           REST API
```

The deterministic screening system remains the foundation, while AI acts as an augmentation layer with graceful fallback behaviour.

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

# Milestone Roadmap

## Engineering & Core Platform

* ✅ M1 — Project Bootstrap
* ✅ M2 — Domain Foundation
* ✅ M3 — Screening Workflow
* ✅ M4 — AI Screening Engine

## Platform Expansion

* ✅ M5 — Health Dashboard & Analytics
* ✅ M6 — Reports & Export
* ✅ M7 — Advanced AI & Safety
* ✅ M8 — Audit & Compliance

## Next Development

* ⏳ M9 — Deployment & Demo Preparation
* ⏳ M10 — Internal SIH Release

---

# Engineering Highlights

* Modular backend architecture
* Clean separation of domain and infrastructure
* Provider-independent AI integration
* Deterministic rule-based baseline
* AI augmentation with graceful fallback
* Structured health insights
* AI safety validation
* Repository and service-based application structure
* Analytics and reporting infrastructure
* Audit and traceability infrastructure
* Comprehensive automated testing
* Capability-oriented Git history
* Detailed implementation reports for major milestones

---

# Documentation

The repository includes:

* Architecture Documentation
* Domain Model Documentation
* Engineering Log
* Sprint Reports
* Milestone Implementation Reports

Implementation reports are maintained for:

* BT-101 — Project Bootstrap
* BT-102 — Domain Foundation
* BT-103 — Screening Workflow
* BT-104 — AI Screening Engine
* BT-105 — Health Dashboard & Analytics
* BT-106 — Reports & Export
* BT-107 — Advanced AI & Safety
* BT-108 — Audit & Compliance

Additional milestone documentation is maintained under:

```text
docs/development/implementation_reports/
```

---

# Built With

* Python 3
* FastAPI
* SQLAlchemy
* Pydantic
* Pytest
* Ollama
* OpenAI SDK

---

# License

See the `LICENSE` file for licensing information.