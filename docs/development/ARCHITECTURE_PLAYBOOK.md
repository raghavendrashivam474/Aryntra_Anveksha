\# Architecture Playbook



> Architectural reference for Aryntra Anveksha.



\---



\# Purpose



This document defines the architectural structure of Aryntra Anveksha.



It specifies:



\- system layers

\- responsibilities

\- dependency rules

\- communication flow

\- extension strategy



Every new feature should integrate into the existing architecture rather than introducing new architectural patterns.



\---



\# Architectural Philosophy



Aryntra Anveksha follows a layered architecture based on Clean Architecture principles.



Each layer has a single responsibility and communicates only with permitted layers.



Business logic remains independent of infrastructure.



The architecture is designed for:



\- maintainability

\- extensibility

\- testability

\- modularity

\- long-term evolution



\---



\# High-Level Architecture



```

&#x20;               REST Clients

&#x20;                    │

&#x20;                    ▼

&#x20;             API Layer (FastAPI)

&#x20;                    │

&#x20;                    ▼

&#x20;            Service Layer

&#x20;                    │

&#x20;        ┌───────────┴───────────┐

&#x20;        ▼                       ▼

&#x20;Decision Engine          Analytics / Reports

&#x20;        │                       │

&#x20;        └───────────┬───────────┘

&#x20;                    ▼

&#x20;            Repository Layer

&#x20;                    │

&#x20;                    ▼

&#x20;           SQLAlchemy Models

&#x20;                    │

&#x20;                    ▼

&#x20;                SQLite Database

```



\---



\# Layer Responsibilities



\---



\## API Layer



Location



```

backend/api/

```



Purpose



Expose HTTP endpoints.



Responsibilities



\- request validation

\- response serialization

\- dependency injection

\- status codes



Must NOT contain



\- business logic

\- SQL queries

\- AI logic



\---



\## Service Layer



Location



```

backend/services/

```



Purpose



Coordinate business workflows.



Responsibilities



\- orchestrate repositories

\- invoke decision engine

\- invoke analytics

\- invoke reports

\- compose responses



Must NOT contain



\- SQL

\- HTTP concerns



\---



\## Domain Layer



Location



```

backend/domain/

```



Purpose



Represent healthcare concepts.



Responsibilities



\- business entities

\- domain validation

\- domain relationships



Must remain independent of:



\- FastAPI

\- SQLAlchemy

\- AI providers



\---



\## Repository Layer



Location



```

backend/repositories/

```



Purpose



Persistence abstraction.



Responsibilities



\- CRUD operations

\- query methods

\- database interaction



Must NOT contain



\- business rules

\- API logic



\---



\## Database Layer



Location



```

backend/database/

```



Purpose



Persistence implementation.



Contains



\- models

\- session

\- engine

\- base



No business logic.



\---



\## Decision Engine



Location



```

backend/decision\_engine/

```



Purpose



Health assessment intelligence.



Modules



\- scoring

\- providers

\- prompts

\- parser

\- merger



The deterministic engine remains the primary source of truth.



AI augments existing assessments.



\---



\## Analytics Layer



Location



```

backend/analytics/

```



Purpose



Generate read-only analytics.



Responsibilities



\- KPIs

\- trends

\- statistics

\- charts

\- exports



Analytics never modify data.



\---



\## Reports Layer



Location



```

backend/reports/

```



Purpose



Generate professional health reports.



Responsibilities



\- report assembly

\- formatting

\- exporting

\- templates



Reports consume existing information only.



\---



\# Dependency Rules



Allowed



```

API

↓



Services

↓



Repositories



↓



Database

```



Services may additionally communicate with:



\- Decision Engine

\- Analytics

\- Reports



Repositories communicate only with the database.



\---



\# Forbidden Dependencies



Domain



❌ FastAPI



❌ SQLAlchemy



❌ Requests



❌ HTTP



❌ AI Providers



\---



Repositories



❌ Business Logic



❌ Analytics



❌ Reports



\---



API



❌ SQL Queries



❌ Business Rules



\---



Analytics



❌ Database Models



Must use repositories.



\---



Reports



❌ Database Models



Must use repositories.



\---



\# Extension Strategy



Future capabilities should extend existing layers.



Examples



New AI Provider



↓



Decision Engine



New Dashboard



↓



Analytics



New Export Format



↓



Reports



New Business Workflow



↓



Services



New Entity



↓



Domain



New Endpoint



↓



API



Avoid introducing new top-level architectural layers unless absolutely necessary.



\---



\# Data Flow



```

Client



↓



API



↓



Service



↓



Repository



↓



Database



↓



Repository



↓



Service



↓



Decision Engine



↓



Analytics / Reports



↓



API



↓



Client

```



\---



\# Architectural Stability



The following architectural decisions are considered stable:



\- Layered architecture

\- Repository pattern

\- Service orchestration

\- Pure domain model

\- Read-only analytics

\- Read-only reporting

\- AI provider abstraction

\- Capability-oriented modules



Future milestones should extend these components rather than redesign them.



\---



\# Architectural Principle



Every module should have:



\- one responsibility

\- clear ownership

\- explicit dependencies

\- well-defined extension points



Aryntra Anveksha grows by extending stable foundations, not by replacing them.

