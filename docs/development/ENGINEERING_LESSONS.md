\# Engineering Lessons — Aryntra Anveksha



\*\*Project:\*\* Aryntra Anveksha



\*\*Purpose\*\*



This document captures permanent engineering lessons discovered during

development.



These lessons are considered part of the project's engineering standards.



Future milestones should extend these principles rather than replacing them.



\---



\# BT-101 — Engineering Foundation



\## Lesson 1 — Architecture First



Build infrastructure before features.



Configuration, logging, exceptions, constants, utilities, and testing

must exist before business logic.



\---



\## Lesson 2 — Clean Layer Separation



Infrastructure must never depend on business logic.



Business logic may depend on infrastructure abstractions only.



\---



\## Lesson 3 — Testing Is Part of Development



Every capability should ship with automated tests.



Features without tests are incomplete.



\---



\# BT-102 — Domain Foundation



\## Lesson 4 — Domain Must Stay Pure



Domain entities contain business rules only.



No ORM.



No REST.



No persistence logic.



\---



\## Lesson 5 — Validate Early



Invalid domain objects should never exist.



Validation belongs inside entity construction.



\---



\## Lesson 6 — Controlled Vocabularies



Enums are the single source of truth.



Never scatter string literals throughout the codebase.



\---



\# BT-103 — Screening Workflow



\## Lesson 7 — Repository Pattern Is the Persistence Boundary



Services never communicate directly with SQLAlchemy.



Repositories isolate persistence.



\---



\## Lesson 8 — Business Logic Lives in Services



Repositories store data.



Services orchestrate workflows.



Responsibilities must remain separated.



\---



\## Lesson 9 — Deterministic Engine Is the Baseline



Rule-based screening remains the primary source of truth.



Future AI augments—not replaces—the deterministic workflow.



\---



\# BT-104 — AI Screening Engine



\## Lesson 10 — AI Must Never Break the Workflow



A screening should always complete successfully.



When AI fails, deterministic assessment must continue without interruption.



\---



\## Lesson 11 — Provider Isolation



Every AI provider implements the same abstraction.



Switching providers must require configuration only.



\---



\## Lesson 12 — AI Is Additive



AI enhances recommendations.



It never replaces the deterministic assessment.



\---



\# BT-105 — Dashboard \& Analytics



\## Lesson 13 — Analytics Is Read-Only



Dashboards consume existing data.



They never modify business state.



\---



\## Lesson 14 — Repository-Driven Analytics



Analytics obtain data exclusively through repositories.



No direct database access.



\---



\## Lesson 15 — Backend Generates Data, Frontend Renders It



Backend returns metrics and chart payloads.



Rendering belongs entirely to the frontend.



\---



\# BT-106 — Reports \& Export



\## Lesson 16 — Reports Are Snapshots



Reports represent completed screenings.



They must remain immutable.



\---



\## Lesson 17 — Presentation Is Separate From Business Logic



Templates control appearance.



Builders control structure.



Services orchestrate.



Responsibilities remain isolated.



\---



\## Lesson 18 — Exporters Must Be Replaceable



PDF, CSV, JSON, Excel, and future exporters share a common abstraction.



Changing an exporter must not affect business logic.



\---



\# Universal Engineering Principles



These rules apply to every future milestone.



\---



\## Single Responsibility



Each module should have one clearly defined purpose.



\---



\## Read Through Repositories



Database access occurs only through repositories.



\---



\## Domain Stability



Avoid modifying the domain layer unless business concepts genuinely evolve.



\---



\## Backward Compatibility



Existing APIs and workflows should continue functioning after each milestone.



\---



\## Capability-Based Commits



Each Git commit represents one complete engineering capability.



\---



\## Documentation Is Code



Every milestone updates:



\- Architecture

\- Engineering Log

\- Implementation Report



Documentation remains synchronized with implementation.



\---



\## Testing Before Completion



A milestone is complete only when:



\- All previous tests pass.

\- New tests pass.

\- No regressions exist.



\---



\## Stable Version Baselines



```

v0.1.0  Engineering Foundation



v0.2.0  Domain Foundation



v0.3.0  Screening Workflow



v0.4.0  AI Screening Engine



v0.4.1  Project Identity



v0.5.0  Dashboard \& Analytics



v0.6.0  Reports \& Export

```



\---



\# Locked Engineering Baseline



The following architectural principles are now considered stable.



✓ Clean Architecture



✓ Repository Pattern



✓ Service Layer



✓ Pure Domain



✓ AI Provider Abstraction



✓ Read-Only Analytics



✓ Read-Only Reporting



✓ Capability-Based Git History



✓ Comprehensive Test Suite



✓ Architecture-First Development



Future milestones (M7–M10) should build upon this foundation rather than redesign it.

