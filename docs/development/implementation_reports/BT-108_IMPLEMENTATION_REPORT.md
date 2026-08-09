\# BT-108 Implementation Report — M8 Audit \& Compliance



\## Ticket Information



\- \*\*Ticket:\*\* BT-108

\- \*\*Milestone:\*\* M8 — Audit \& Compliance

\- \*\*Project:\*\* Aryntra Anveksha — AI-Powered Health Screening \& Insight Platform

\- \*\*Status:\*\* Complete

\- \*\*Date:\*\* 2026-08-08



\---



\## Objective



Build a dedicated audit and compliance layer around the existing Anveksha platform so the system can answer:



\- Who performed an action

\- What action occurred

\- Which patient, screening, assessment, or report was affected

\- When the action occurred

\- What outcome resulted

\- Whether AI was used, failed, or fell back to deterministic behaviour



This milestone was explicitly implemented \*\*without redesigning\*\* the screening engine, AI engine, dashboard, or reporting module.



M8 adds \*\*traceability\*\*, not product rewrites.



\---



\## Implementation Summary



M8 introduced a complete audit subsystem with:



\- Controlled audit vocabularies

\- Immutable domain audit events

\- Persistent audit storage

\- Repository and service layers

\- Read-only audit API endpoints

\- Screening workflow instrumentation

\- AI success/failure/fallback audit coverage

\- Correlation support across related events

\- Sensitive-data-safe metadata handling

\- Comprehensive automated tests

\- Architecture and compliance documentation



\---



\## Baseline and Outcome



| Metric | Value |

|---|---:|

| Test baseline before M8 | 995 passing |

| Test total after M8 | 1126 passing |

| New tests added in M8 | 131 |

| Regressions introduced | 0 |



\*\*Result:\*\* All existing behaviour was preserved and the complete regression suite remained green.



\---



\## Scope Delivered



\### 1. Audit Domain Model



Implemented immutable audit domain objects:



\- `AuditActor`

\- `AuditResource`

\- `AuditEvent`



`AuditEvent` captures:



\- `id`

\- `timestamp`

\- `action`

\- `actor`

\- `resource`

\- `outcome`

\- `correlation\_id`

\- `metadata`

\- `source`



The event model was implemented as a \*\*frozen dataclass\*\* to reinforce append-only audit behaviour at the application level.



\---



\### 2. Controlled Audit Vocabulary



Implemented strict enums for all major audit concepts:



\#### AuditAction



\- PATIENT\_CREATED

\- PATIENT\_VIEWED

\- PATIENT\_UPDATED

\- PATIENT\_DELETED

\- SCREENING\_CREATED

\- SCREENING\_STARTED

\- RESPONSE\_SUBMITTED

\- SCREENING\_COMPLETED

\- SCREENING\_ABANDONED

\- ASSESSMENT\_GENERATED

\- AI\_ASSESSMENT\_GENERATED

\- AI\_ASSESSMENT\_FAILED

\- RECOMMENDATIONS\_GENERATED

\- REPORT\_GENERATED

\- REPORT\_EXPORTED

\- LOGIN\_SUCCESS

\- LOGIN\_FAILED

\- LOGOUT



\#### AuditActorType



\- USER

\- SYSTEM

\- AI\_PROVIDER

\- ADMIN

\- CLINICIAN

\- VIEWER



\#### AuditResourceType



\- PATIENT

\- SCREENING

\- ASSESSMENT

\- REPORT

\- SYSTEM



\#### AuditOutcome



\- SUCCESS

\- FAILURE

\- PARTIAL



This established a stable controlled vocabulary for current and future milestones.



\---



\### 3. Audit Persistence Layer



Implemented a dedicated audit persistence model:



\- SQLAlchemy ORM model: `AuditEventModel`

\- Table: `audit\_events`



Stored fields include:



\- event identity

\- timestamp

\- action

\- actor type and actor id

\- resource type and resource id

\- outcome

\- correlation id

\- metadata JSON

\- source



Indexes were added for common query paths:



\- resource type + resource id

\- actor type + actor id

\- action

\- correlation id

\- timestamp



This supports efficient audit lookup and timeline reconstruction.



\---



\### 4. Append-Only Repository Design



Implemented `AuditRepository` with \*\*append-only behaviour\*\*.



Supported operations:



\- `record()`

\- `get\_by\_id()`

\- `get\_all()`

\- `find\_by\_resource()`

\- `find\_by\_actor()`

\- `find\_by\_correlation()`



Intentionally \*\*not implemented\*\*:



\- `update()`

\- `delete()`



This preserves historical truth and aligns with compliance expectations for audit logs.



\---



\### 5. Central Audit Service



Implemented `AuditService` as the single entry point for audit recording.



Responsibilities:



\- Build `AuditEvent` objects

\- Persist through `AuditRepository`

\- Expose read/query methods

\- Keep the rest of the application from writing directly to the audit table



Important design choice:



\- `AuditService.record()` is \*\*non-raising\*\*

\- If audit persistence fails, the error is logged and the primary business flow continues



This mirrors existing fault-tolerant design principles established in M7 around AI fallback and non-disruptive augmentation.



\---



\### 6. Screening Workflow Integration



Instrumented the existing `ScreeningService` without changing its public constructor or return contracts.



Audit events now record:



\#### Patient workflow

\- `PATIENT\_CREATED`

\- `PATIENT\_VIEWED`



\#### Screening workflow

\- `SCREENING\_CREATED`

\- `RESPONSE\_SUBMITTED`

\- `SCREENING\_COMPLETED`



\#### Deterministic assessment workflow

\- `ASSESSMENT\_GENERATED`



\#### Recommendation workflow

\- `RECOMMENDATIONS\_GENERATED`



These integrations were added as observational side effects only. Existing deterministic logic and response shapes were preserved.



\---



\### 7. AI Audit Integration



M7 established the importance of preserving deterministic assessment as the source of truth while adding AI augmentation safely.



M8 now records AI workflow outcomes explicitly:



\#### On AI success

\- `AI\_ASSESSMENT\_GENERATED`



Metadata captured:

\- provider

\- model

\- confidence

\- prompt\_version

\- fallback\_used = false



Actor recorded as:

\- `actor\_type = AI\_PROVIDER`

\- `actor\_id = <provider name>`



\#### On AI failure / fallback

\- `AI\_ASSESSMENT\_FAILED`



Metadata captured:

\- `fallback\_used = true`



Outcome recorded as:

\- `PARTIAL`



This makes it possible to determine whether a screening result was AI-enhanced or whether deterministic fallback was used.



\---



\### 8. Correlation IDs



Implemented correlation support using the screening session ID for workflow-linked audit events.



This allows all related actions for a screening completion to be connected, such as:



\- SCREENING\_COMPLETED

\- ASSESSMENT\_GENERATED

\- RECOMMENDATIONS\_GENERATED

\- AI\_ASSESSMENT\_GENERATED or AI\_ASSESSMENT\_FAILED



This is useful for:



\- audit review

\- incident debugging

\- workflow tracing

\- compliance investigation



\---



\### 9. Read-Only Audit API



Implemented dedicated read-only API endpoints:



\- `GET /audit/events`

\- `GET /audit/events/{id}`

\- `GET /audit/resources/{resource\_type}/{resource\_id}`



Supported filters on `GET /audit/events`:



\- `actor\_id`

\- `actor\_type`

\- `action`

\- `resource\_type`

\- `resource\_id`

\- `outcome`

\- `correlation\_id`

\- `date\_from`

\- `date\_to`



These endpoints enable timeline review and audit inspection without introducing any write surface.



\---



\### 10. Sensitive Data Protection



A key M8 compliance principle was:



\*\*Auditability does not mean copying sensitive data everywhere.\*\*



The implementation deliberately avoids logging:



\- passwords

\- API keys

\- tokens

\- raw LLM prompts

\- full patient records

\- full screening answers

\- secret configuration values



Instead, audit metadata is limited to safe operational context such as:



\- patient ID

\- screening ID

\- assessment ID

\- provider name

\- model name

\- risk level

\- confidence

\- report/export format

\- fallback indicators



This keeps the audit layer useful without turning it into a privacy risk.



\---



\## Files Created



\### Backend audit module



\- `backend/audit/\_\_init\_\_.py`

\- `backend/audit/enums.py`

\- `backend/audit/models.py`

\- `backend/audit/db\_models.py`

\- `backend/audit/repository.py`

\- `backend/audit/service.py`

\- `backend/audit/schemas.py`



\### API



\- `backend/api/audit.py`



\### Documentation



\- `docs/architecture/AUDIT\_ARCHITECTURE.md`



\### Tests



\- `backend/testing/test\_audit/\_\_init\_\_.py`

\- `backend/testing/test\_audit/test\_domain.py`

\- `backend/testing/test\_audit/test\_enums.py`

\- `backend/testing/test\_audit/test\_repository.py`

\- `backend/testing/test\_audit/test\_service.py`

\- `backend/testing/test\_audit/test\_integration.py`

\- `backend/testing/test\_audit/test\_api.py`



\---



\## Files Modified



\- `backend/app.py`

\- `backend/services/screening\_service.py`

\- `backend/database/\_\_init\_\_.py` (model registration support)



\---



\## Database Design



\### Table: `audit\_events`



| Column | Purpose |

|---|---|

| `id` | Unique audit event identifier |

| `timestamp` | UTC event timestamp |

| `action` | Controlled audit action |

| `actor\_type` | Actor category |

| `actor\_id` | Actor identifier |

| `resource\_type` | Resource category |

| `resource\_id` | Resource identifier |

| `outcome` | SUCCESS / FAILURE / PARTIAL |

| `correlation\_id` | Workflow grouping identifier |

| `metadata\_json` | Safe contextual metadata |

| `source` | Component that recorded the event |



\---



\## Testing Summary



M8 added \*\*131 new tests\*\* across six test modules.



\### Domain tests

Validated:



\- event creation

\- default value generation

\- immutability

\- serialization

\- actor/resource correctness



\### Enum tests

Validated:



\- complete vocabulary presence

\- invalid value rejection

\- string enum behaviour



\### Repository tests

Validated:



\- create/record behaviour

\- lookup by ID

\- list all

\- filtering by action

\- filtering by actor

\- filtering by resource

\- filtering by outcome

\- filtering by correlation ID

\- ordering

\- append-only contract



\### Service tests

Validated:



\- event recording

\- metadata handling

\- AI provider events

\- failure/partial events

\- correlation grouping



\### Integration tests

Validated real workflow-to-audit behaviour for:



\- patient creation

\- screening creation

\- response submission

\- screening completion

\- assessment generation

\- recommendation generation

\- AI event generation/failure

\- correlation linking



\### API tests

Validated:



\- 200 responses

\- empty-state responses

\- list responses

\- filter behaviour

\- get-by-ID behaviour

\- 404 handling

\- resource timeline behaviour

\- ordering

\- invalid resource type handling



\---



\## Issues Encountered



\### 1. Audit API tests initially failed with 404



Root cause:

\- `backend/app.py` had not actually been updated to include the audit router

\- The original PowerShell replacement approach did not modify the file as intended



Resolution:

\- Rewrote `backend/app.py` directly with `Set-Content`

\- Registered:

&#x20; - `backend.api.audit.router`

&#x20; - `backend.audit.db\_models.AuditEventModel`



Outcome:

\- All API tests passed after explicit router registration



\---



\## Architecture Notes



The final architecture is:



&#x20;   Application Layer

&#x20;       ↓

&#x20;   AuditService

&#x20;       ↓

&#x20;   AuditRepository

&#x20;       ↓

&#x20;   audit\_events table

&#x20;       ↓

&#x20;   Read-only Audit API



This keeps audit concerns:



\- centralized

\- testable

\- append-only

\- isolated from domain logic

\- easy to extend in M9/M10



\---



\## M8 Behavioural Guarantees



This implementation preserves the following project contracts:



\- deterministic screening assessment remains the source of truth

\- AI augmentation remains additive and non-blocking

\- screening completion behaviour was not changed

\- API contracts for existing endpoints were not broken

\- no existing tests required deletion or weakening

\- audit concerns remain observational, not invasive



These were implemented intentionally in response to M7 lessons around service/API contract stability and deterministic-source-of-truth preservation.



\---



\## Compliance Notes



M8 establishes the engineering foundation for future compliance work, but does \*\*not\*\* declare legal policy.



Specifically:



\- retention duration is \*\*not hard-coded\*\*

\- legal retention policy remains to be defined by compliance/legal stakeholders

\- access control for audit data is \*\*not enforced yet\*\*

\- M9 will need to apply authorization/RBAC around audit visibility



\---



\## Forward Compatibility



M8 was designed to support M9 and M10 cleanly.



\### For M9 — Security \& Role Management

Ready for:

\- authenticated actors

\- role-aware actor types

\- login/logout auditing

\- restricted access to audit endpoints



\### For M10 — Deployment \& DevOps

Ready for:

\- production retention policy implementation

\- database-level immutability controls

\- infrastructure-level backup and archival strategies

\- operational monitoring around audit volume and usage



\---



\## Definition of Done Review



| Capability | Status |

|---|---|

| Audit event model | ✅ |

| Controlled audit actions | ✅ |

| Actor/resource tracking | ✅ |

| Timestamp tracking | ✅ |

| Correlation IDs | ✅ |

| Persistent audit storage | ✅ |

| Append-only behaviour | ✅ |

| Audit repository | ✅ |

| Audit service | ✅ |

| Screening integration | ✅ |

| AI integration | ✅ |

| Audit API | ✅ |

| Filtering/querying | ✅ |

| Sensitive-data protection | ✅ |

| Automated tests | ✅ |

| Integration tests | ✅ |

| Documentation | ✅ |

| Existing regression suite intact | ✅ |



\---



\## Final Outcome



M8 successfully transformed Anveksha from a system that could screen, assess, and explain into one that can also \*\*prove what happened\*\*.



At the end of BT-108, the platform can now support questions like:



\- Show me everything that happened to Screening `#123`

\- Was AI used for this result

\- Which provider produced the AI output

\- Did fallback occur

\- When was the assessment generated

\- What recommendations were created

\- Which actor or subsystem performed each action



This milestone makes the platform materially more trustworthy, reviewable, and operationally accountable, while preserving all prior milestone behaviour.



\---



\## Final Verification



\- \*\*All tests passing:\*\* `1126 passed`

\- \*\*Regression count:\*\* `0`

\- \*\*M8 status:\*\* Complete

