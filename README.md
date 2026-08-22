# Aryntra Anveksha

> AI-powered preventive health screening platform built for **Smart India Hackathon (SIH) 2025 — Problem Statement PS25095**.

Aryntra Anveksha is a production-oriented preventive health screening platform that enables users to complete structured health screenings and receive deterministic risk assessments enhanced with AI-generated explanations, health insights, and personalized recommendations.

Built on top of the **Aryntra Starter** engineering framework, Anveksha follows a modular, testable, and extensible architecture that separates reusable engineering infrastructure from healthcare-specific domain capabilities.

---

## Vision

Build an AI-assisted preventive health screening platform that is:

- **Reliable** — deterministic decision-making remains the foundation.
- **Explainable** — users receive understandable assessment context and insights.
- **Safe** — AI output is validated and can gracefully fall back to deterministic behaviour.
- **Auditable** — important screening and AI outcomes can be traced.
- **Extensible** — new providers, capabilities, analytics, and interfaces can be added without restructuring the core system.

---

# Release & Development Status

## Latest Tagged Release

**v0.9.4 — M9.4 Dashboard Analytics**

Released from the `main` branch at merge commit:

f7ca3a3
Merge branch 'feature/m9-4-dashboard'

The v0.9.4 tag represents the completed M9.4 Dashboard Analytics capability.

Current Development State

M9.4 — Dashboard Analytics completed

The project has progressed through the M1–M9.4 development sequence, covering the core healthcare domain, screening workflow, AI capabilities, results experience, analytics, reporting infrastructure, and audit infrastructure.

The next planned development capabilities are:

M9.5 — Reports UI
M9.6 — Audit UI
---
```text
The corresponding backend/API infrastructure already exists for these capabilities.

Current Capabilities
Engineering Foundation
✅ Configuration Framework
✅ Logging Framework
✅ Exception Framework
✅ Constants Framework
✅ Utility Library
✅ Testing Infrastructure
Healthcare Domain
✅ Patient Management
✅ Screening Sessions
✅ Screening Questions
✅ Patient Responses
✅ Risk Assessment
✅ Recommendations
Screening Workflow
✅ Database Layer
✅ Repository Layer
✅ Service Layer
✅ REST API
✅ Deterministic Scoring Engine
✅ Recommendation Engine
✅ Persisted Screening Results
✅ Results Retrieval
Results Experience
✅ Screening Results Page
✅ Risk Assessment Display
✅ Assessment Summary
✅ AI Health Insights
✅ Personalized Recommendations
✅ Safety Notice
✅ Loading States
✅ Missing Session Handling
✅ Result Not Found Handling
✅ API Error Handling
✅ Results Data Caching / Retrieval
Artificial Intelligence
✅ AI Provider Abstraction
✅ Ollama Provider
✅ OpenAI Provider
✅ Mock Provider
✅ Provider Factory Architecture
✅ Prompt Builder
✅ AI Response Parser
✅ AI Recommendation Engine
✅ Deterministic Fallback Mechanism
✅ Structured Health Insights
✅ AI Safety Validation
✅ AI Success / Failure / Fallback Tracking
Dashboard & Analytics
✅ Health Dashboard
✅ Dashboard Summary KPIs
✅ Patient Statistics
✅ Screening Statistics
✅ Risk Distribution
✅ Gender Distribution
✅ Age Distribution
✅ Screening Trend Analysis
✅ Time-range filtering
✅ Chart-ready datasets
✅ Dashboard empty state
✅ Dashboard refresh capability
✅ Real database-backed analytics
Reporting
✅ Health Report Generation Infrastructure
✅ Report API
✅ Report Export Infrastructure
⏳ Reports UI
Audit & Compliance
✅ Audit Domain Events
✅ Persistent Audit Records
✅ Audit Repository
✅ Audit Service
✅ Read-only Audit API
✅ Screening Audit Instrumentation
✅ AI Success / Failure / Fallback Auditing
⏳ Audit UI

```
Features:
```
Patient Management
Patient registration
Patient profile management
Screening history
Persistent patient records
Health Screening
Structured health questionnaire
Patient response collection
Deterministic scoring
Risk classification
Screening completion workflow
Persisted screening results
AI Assistance
AI-generated assessment summaries
Structured health insights
Personalized recommendations
Provider-agnostic AI architecture
AI safety validation
Deterministic fallback behaviour
AI success/failure tracking
```
The deterministic screening engine remains the source of truth for risk classification. AI operates as an augmentation layer rather than replacing the deterministic decision system.

Results:
```
Risk assessment presentation
Assessment summary
AI-generated insights
Personalized recommendations
Safety messaging
Result loading/error/empty states
Persisted result retrieval
Analytics & Dashboard
Dashboard KPI summary
Total patients
Total screenings
Completion rate
Response statistics
Recommendation statistics
Risk distribution
Gender distribution
Age distribution
Screening activity trends
Chart-ready analytics datasets
Configurable dashboard time ranges
```
All dashboard metrics are generated from persisted application data rather than frontend hardcoded values.

Reporting
Structured health reports
Report generation infrastructure
Report API
Export infrastructure

The reporting backend capability exists; the user-facing Reports UI is planned for M9.5.

Auditability
Immutable audit events
Screening activity traceability
AI outcome tracking
AI failure tracking
AI fallback tracking
Read-only audit inspection API

The user-facing Audit UI is planned for M9.6.

Backend Architecture

Aryntra Anveksha follows a layered backend architecture:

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
          ┌─────────────────────┼─────────────────────┐
          │                     │                     │
      Analytics              Reports                Audit
          │                     │                     │
          └─────────────────────┴─────────────────────┘
                                │
                           REST API
Core architectural principles
Deterministic decision-making remains foundational.
AI augments deterministic results rather than replacing them.
Domain logic is separated from infrastructure.
Persistence is accessed through repositories.
Business workflows are implemented through services.
External AI providers are abstracted behind provider interfaces.
Analytics consume persisted domain data.
Audit infrastructure provides traceability across important workflows.
Technology Foundation

Aryntra Anveksha is built on Aryntra Starter, providing reusable engineering capabilities including:

Configuration
Logging
Exception handling
Constants
Utility libraries
Engineering standards
Testing infrastructure

This allows Anveksha to focus on healthcare-specific capabilities while reusing established engineering foundations.

Technology Stack
Backend
Python 3
FastAPI
SQLAlchemy
Pydantic
Pytest
Ollama
OpenAI SDK
Frontend
Next.js 14
React
TypeScript
Tailwind CSS
Jest
React Testing Library
Database
SQLAlchemy-based persistence layer
Relational database architecture
Quality & Verification

The current implementation has been verified through automated testing.

Backend
1126 tests passed
0 failures
Frontend
132 tests passed
0 failures
Frontend Production Build
✓ Compiled successfully
✓ Linting and type checking passed
✓ Static page generation passed
✓ Production build passed

The M9.4 dashboard was verified against real persisted application data, with dashboard metrics and distributions generated from the database.

Release History
Release	Milestone	Status
v0.9.2	M9.2 — Patient Screening Experience	✅ Released
v0.9.3	M9.3 — Results & AI Experience	✅ Released
v0.9.4	M9.4 — Dashboard Analytics	✅ Released
v0.9.4
Aryntra Anveksha v0.9.4 — M9.4 Dashboard Analytics

The release includes:
```
Dashboard analytics API
Dashboard frontend
KPI summary
Statistical distributions
Screening trends
Chart-ready datasets
Dashboard tests
M9.4 implementation report
Project Structure
Aryntra_Anveksha/
│
├── backend/
│   ├── api/
│   ├── core/
│   ├── database/
│   ├── decision_engine/
│   ├── domain/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── testing/
│
├── frontend/
│   └── src/
│       ├── app/
│       ├── components/
│       ├── features/
│       │   ├── analytics/
│       │   └── results/
│       ├── hooks/
│       ├── lib/
│       └── types/
│
├── docs/
│   ├── architecture/
│   ├── development/
│   │   └── implementation_reports/
│   └── planning/
│
└── LICENSE

```
Milestone Roadmap
```
Engineering & Core Platform
✅ M1 — Project Bootstrap
✅ M2 — Domain Foundation
✅ M3 — Screening Workflow
✅ M4 — AI Screening Engine
Platform Expansion
✅ M5 — Health Dashboard & Analytics foundation
✅ M6 — Reports & Export infrastructure
✅ M7 — Advanced AI & Safety
✅ M8 — Audit & Compliance
Product Experience
✅ M9.1 — Screening platform progression
✅ M9.2 — Patient Screening Experience
✅ M9.3 — Results & AI Experience
✅ M9.4 — Dashboard Analytics
⏳ M9.5 — Reports UI
⏳ M9.6 — Audit UI
Future
⏳ M10 — Internal SIH Release / Demo Preparation
M9.5 — Reports UI
```
The next planned capability is the user-facing Reports experience.

Existing infrastructure:

backend/api/reports.py
frontend/src/lib/api/reports.ts
frontend/src/features/reports/

The objective is to expose the existing reporting capability through a complete frontend experience without inventing new backend behaviour.

M9.6 — Audit UI

Following the Reports UI, the Audit experience will expose the existing audit infrastructure through a read-only frontend interface.

Existing infrastructure includes:

backend/api/audit.py
frontend/src/hooks/use-audit.ts
frontend/src/features/audit/

The Audit UI will focus on:

Audit event visibility
Screening activity traceability
AI outcome tracking
AI failure/fallback visibility
Read-only inspection
Engineering Highlights
Modular backend architecture
Clean separation of domain and infrastructure
Provider-independent AI integration
Deterministic rule-based baseline
AI augmentation with graceful fallback
Structured health insights
AI safety validation
Repository and service-based application structure
Real database-backed analytics
Dashboard KPI and statistical analytics
Screening trend analysis
Reporting infrastructure
Audit and traceability infrastructure
Dedicated frontend feature modules
Comprehensive automated testing
Capability-oriented Git history
Tagged milestone releases
Detailed implementation reports for major milestones
Documentation

The repository includes:

Architecture Documentation
Domain Model Documentation
Engineering Logs
Sprint Reports
Milestone Implementation Reports
Post-deployment Bug Investigation Reports
Development Planning Documentation

Implementation reports are maintained under:

docs/development/implementation_reports/

Major documented capabilities include:

BT-101 — Project Bootstrap
BT-102 — Domain Foundation
BT-103 — Screening Workflow
BT-104 — AI Screening Engine
BT-105 — Health Dashboard & Analytics
BT-106 — Reports & Export
BT-107 — Advanced AI & Safety
BT-108 — Audit & Compliance
M9.3 — Results & AI Experience
M9.3 — Post-deployment Bug Investigation
M9.4 — Dashboard Analytics
Development Philosophy

Aryntra Anveksha follows a capability-oriented development approach.

Each major capability is:

Design
   ↓
Implement
   ↓
Test
   ↓
Document
   ↓
Integrate
   ↓
Verify
   ↓
Tag / Release

The project favours small, traceable changes over large undifferentiated commits.

The Git history therefore separates major capabilities such as:

feat(api): ...
feat(frontend): ...
fix(frontend): ...
docs(m9.x): ...

This keeps implementation history understandable and makes milestone state reproducible.

License

See the LICENSE file for licensing information.
