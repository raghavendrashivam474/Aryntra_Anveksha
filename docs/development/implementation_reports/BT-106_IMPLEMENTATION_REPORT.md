```markdown
# BT-106 Implementation Report — M6 Reports & Export

## Ticket Information

- **Ticket:** BT-106
- **Milestone:** M6 — Reports & Export
- **Project:** Aryntra Anveksha — AI-Powered Health Screening & Insight Platform
- **Status:** Complete

---

## Objective

Transform any completed health screening into a stable, professional, exportable health report that can be consumed by APIs, applications, users, clinicians, and future integrations — without modifying existing domain models, business logic, database schema, or existing API contracts.

---

# 1. What Existed Before BT-106

By the end of M5, Aryntra Anveksha already had a functional screening and AI pipeline with dashboard and analytics capabilities.

The existing flow was:

```text
Patient
  ↓
Screening Session
  ↓
Questions / Responses
  ↓
Deterministic Risk Assessment
  ↓
AI Assessment
  ↓
Recommendations
  ↓
Combined Screening Result
  ↓
Dashboard / Analytics
```

The system could successfully perform screening, calculate deterministic risk, generate AI assessment, provide recommendations, and expose the resulting information through the existing application.

However, there was no dedicated reporting subsystem.

The following capabilities did not exist:

* Report domain or DTO layer
* Report transformation layer
* Report formatting layer
* Report template registry
* Export engine
* Report orchestration service
* Dedicated Report API
* Report-specific automated test suite

Therefore, the system could generate and display health information, but it could not transform a completed screening into a stable, reusable, portable health-report artifact.

The missing abstraction was essentially:

```text
Screening Result
      ↓
   ????
      ↓
Professional Health Report
```

BT-106 was created to solve this gap.

---

# 2. Problem BT-106 Was Designed to Solve

The central problem was not simply:

> "How do we generate a PDF?"

The actual problem was:

> **How do we create a stable reporting abstraction around the existing screening system without coupling reporting to the domain model or changing existing behaviour?**

The report needed to be:

* Structured
* Immutable
* Read-only
* Reusable
* Exportable
* Template-driven
* API-accessible
* Extensible
* Independent from the existing domain model

The same report should be capable of producing multiple representations:

```text
                 HealthReport
                     │
          ┌──────────┼──────────┐
          ↓          ↓          ↓
         JSON       CSV        PDF
```

The report itself should remain the canonical representation.

---

# 3. Architectural Decision

Instead of modifying existing screening entities to become report objects, BT-106 introduced a dedicated reporting layer around the existing system.

The resulting architecture became:

```text
Existing Domain
      ↓
Completed Screening
      ↓
Report Builder
      ↓
Immutable HealthReport DTO
      ↓
 ┌────┴─────┐
 ↓          ↓
Formatter  Exporter
              │
       ┌──────┼──────┐
       ↓      ↓      ↓
      JSON   CSV    PDF
              │
              ↓
        Report Service
              │
              ↓
          REST API
```

This created a clean separation between:

```text
Health Screening Domain
        ≠
Reporting System
```

The reporting system consumes existing domain information but does not redefine the domain.

---

# 4. What Was Implemented

## 4.1 Immutable Report Model

A dedicated immutable report model was introduced.

The report system contains:

* `ReportHeader`
* `PatientInformation`
* `ScreeningSummary`
* `AssessmentSummary`
* `AIInsights`
* `RecommendationItem`
* `RecommendationSection`

with:

* `HealthReport`

as the root report object.

The structure is:

```text
HealthReport
├── header
├── patient
├── screening
├── assessment
├── ai_insights
├── recommendations
└── disclaimer
```

All report objects use `frozen=True`.

Collection fields use tuples rather than mutable lists.

This establishes the report as a **snapshot**.

Generating a report cannot accidentally mutate:

* Patient state
* Screening state
* Assessment state
* AI insight state
* Recommendation state

---

# 5. Domain → Report Transformation

A dedicated builder layer was introduced.

Instead of allowing exporters to directly understand domain entities, the system now performs:

```text
Existing Domain Entities
        ↓
Report Builders
        ↓
Report DTOs
        ↓
HealthReport
```

This creates a stable transformation boundary.

The reporting representation can therefore evolve independently from:

* Patient
* ScreeningSession
* Assessment
* Recommendation
* AI domain structures

This was an important architectural decision because future report changes should not require changes to the underlying health-screening domain.

---

# 6. Formatting Layer

A dedicated formatter layer was introduced for presentation-oriented transformations.

Responsibilities include:

```text
datetime
    ↓
display string

risk score
    ↓
display value

duration
    ↓
human-readable duration

confidence
    ↓
display representation
```

The formatter keeps presentation concerns outside the domain layer.

This prevents report-specific formatting decisions from leaking into core screening logic.

---

# 7. Template System

A report template registry was introduced.

The reporting architecture supports multiple templates without requiring the export system to be redesigned.

The initial structure supports:

```text
Default Template
Summary Template
Clinical Template
```

and leaves room for future specialised templates such as:

```text
Hospital Branding
Clinic Branding
Specialised Clinical Report
Organisation-specific Report
```

The template system therefore becomes an extension point rather than a hardcoded presentation layer.

---

# 8. Export Layer

Three export engines were implemented:

```text
JSONExporter
CSVExporter
PDFExporter
```

All three consume the same immutable `HealthReport`.

```text
                 HealthReport
                     │
          ┌──────────┼──────────┐
          ↓          ↓          ↓
       JSONExporter CSVExporter PDFExporter
          ↓          ↓          ↓
        JSON        CSV        PDF
```

This ensures:

> **Formats are outputs, not separate sources of truth.**

The canonical representation remains `HealthReport`.

---

# 9. Report Service

A dedicated `ReportService` was introduced to orchestrate the complete reporting process.

The flow is:

```text
Screening ID
    ↓
Load completed screening
    ↓
Build report
    ↓
Apply template
    ↓
Format
    ↓
Export
    ↓
Return bytes / data
```

This prevents API endpoints from needing to understand:

* domain transformation
* report construction
* formatting
* template selection
* exporter implementation

The service becomes the central reporting orchestration boundary.

---

# 10. Report API

A dedicated API router was introduced:

```text
backend/api/reports.py
```

Four reporting endpoints were implemented.

This gives consumers a proper reporting interface instead of requiring them to reconstruct reports manually from screening APIs.

The reporting system therefore became a first-class application capability.

---

# 11. Problems Encountered During Implementation

## Problem 1 — Dataclass Serialization With datetime Values

### What Happened

The first JSON serialization implementation used:

```python
dataclasses.asdict()
```

followed by:

```python
json.dumps()
```

The resulting dictionary still contained `datetime` objects.

The pipeline therefore became:

```text
HealthReport
    ↓
dataclasses.asdict()
    ↓
Nested Dictionary
    ↓
datetime still present
    ↓
json.dumps()
    ↓
TypeError
```

### Root Cause

`dataclasses.asdict()` recursively converts dataclass objects, but it does not automatically convert `datetime` values into JSON-compatible strings.

### Fix

The `asdict()` approach was removed.

The serializer was rewritten to recursively inspect dataclass fields using:

```python
dataclasses.fields()
```

and:

```python
getattr()
```

Values are processed according to their actual type.

`datetime` values are explicitly converted to ISO-format strings.

The corrected pipeline became:

```text
Dataclass
    ↓
Inspect fields
    ↓
Recursive serialization
    ↓
datetime → ISO string
    ↓
JSON
```

This produced deterministic and JSON-compatible serialization.

---

# 12. Problem 2 — Incorrect Summary-Size Test

### What Happened

A test attempted to prove that the summary report was smaller than the full report by comparing the number of top-level keys:

```python
len(summary.keys()) < len(full.keys())
```

The test failed.

### Root Cause

The assumption was incorrect.

The full report is deeply nested:

```text
header
patient
screening
assessment
ai_insights
recommendations
disclaimer
```

while the summary report is intentionally flat and contains scalar fields.

Therefore, top-level key count is not a meaningful measure of structural size.

### Fix

The test was replaced with two tests:

```text
test_summary_is_flat_not_nested
test_summary_values_are_scalars
```

These tests validate the actual contract instead of an accidental implementation detail.

This was correctly treated as a **test specification problem**, not a production-code problem.

---

# 13. Problem 3 — Existing API Infrastructure Accidentally Overwritten

### What Happened

During file generation, the existing:

```text
backend/api/__init__.py
```

was accidentally overwritten with an empty string.

The existing application relied on that file to export existing routers.

This caused existing API tests to fail with:

```text
ImportError
```

and temporarily broke:

```text
34 existing API tests
```

### Root Cause

The PowerShell file-writing process treated an existing tracked file as though it were a new file.

### Fix

The original file was restored from Git:

```powershell
git checkout HEAD -- api/__init__.py
```

The existing router exports were recovered.

The new report router was then registered directly in `app.py` instead of modifying the existing `__init__.py` export structure.

### Engineering Lesson

Existing tracked files must never be overwritten with an empty string unless that change is intentional.

This became especially important because PowerShell automation was heavily used during implementation.

---

# 14. Problem 4 — Deprecated datetime API

### What Happened

The initial implementation used:

```python
datetime.utcnow()
```

Python 3.12+ deprecates this API.

### Fix

A dedicated helper was introduced:

```python
def _now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)
```

This:

1. Uses the modern timezone-aware API.
2. Removes timezone information afterward to remain compatible with the project's existing naive datetime representation.

Therefore, timestamp generation was modernised without forcing a broad datetime representation change across the existing system.

---

# 15. Problem 5 — ResourceWarning

### What Happened

The full test suite showed:

```text
ResourceWarning:
unclosed database in <sqlite3.Connection object>
```

### Investigation

The warning was traced to the pre-existing SQLite test infrastructure.

The reporting module does not directly create database connections.

### Resolution

The issue was documented as a separate connection-lifecycle cleanup item.

No unrelated changes were introduced into BT-106.

This prevented scope expansion and kept M6 focused on reporting.

---

# 16. Files Created

## Reporting Module

```text
backend/reports/__init__.py
backend/reports/dto.py
backend/reports/formatter.py
backend/reports/builders.py
backend/reports/templates.py
backend/reports/exporters.py
backend/reports/report_service.py
```

## API

```text
backend/api/reports.py
```

## Tests

```text
backend/testing/test_reports/conftest.py
backend/testing/test_reports/test_builder.py
backend/testing/test_reports/test_formatter.py
backend/testing/test_reports/test_export.py
backend/testing/test_reports/test_service.py
backend/testing/test_reports/test_api.py
```

**Total: 1,416 lines across 14 files.**

---

# 17. What Deliberately Did Not Change

BT-106 was intentionally implemented without modifying:

```text
Domain model
Database schema
Screening business logic
Existing API contracts
Core scoring engine
AI engine behaviour
```

The reporting layer sits around these capabilities.

The architectural boundary is:

```text
Existing Anveksha
       │
       ▼
Completed Screening
       │
       ▼
Reporting Layer
```

rather than embedding reporting logic inside the existing domain.

This prevented unnecessary coupling and protected the existing system from regression.

---

# 18. What Exists After BT-106

After M6, Anveksha has a complete reporting subsystem:

```text
backend/
│
├── reports/
│   ├── __init__.py
│   ├── dto.py
│   ├── formatter.py
│   ├── builders.py
│   ├── templates.py
│   ├── exporters.py
│   └── report_service.py
│
├── api/
│   └── reports.py
│
└── testing/
    └── test_reports/
        ├── conftest.py
        ├── test_builder.py
        ├── test_formatter.py
        ├── test_export.py
        ├── test_service.py
        └── test_api.py
```

The system can now take a completed screening and produce a stable report artifact.

---

# 19. End-to-End Capability After BT-106

Before:

```text
Screening
   ↓
Assessment
   ↓
API Result
   ↓
Dashboard
```

After:

```text
Completed Screening
       ↓
Report Builder
       ↓
Immutable HealthReport
       ↓
   ┌───┼────┐
   ↓   ↓    ↓
 JSON CSV  PDF
       ↓
 Report API
```

The completed screening is therefore no longer merely an API response.

It can now become a **portable health-report artifact**.

---

# 20. Baseline and Final Outcome

| Metric                      | Value |
| --------------------------- | ----: |
| Tests passing before BT-106 |   778 |
| New tests added             |   123 |
| Tests passing after BT-106  |   901 |
| Regressions introduced      |     0 |

Final verification:

```text
BT-106 tests:       123 passed
Existing tests:     778 passed
──────────────────────────────
Total:              901 passed

Failures:           0
Regressions:        0
```

---

# 21. Definition of Done

| Capability                | Status |
| ------------------------- | ------ |
| Report service            | ✅      |
| Immutable report DTOs     | ✅      |
| JSON export               | ✅      |
| CSV export                | ✅      |
| PDF export                | ✅      |
| Formatter layer           | ✅      |
| Template registry         | ✅      |
| REST API                  | ✅      |
| 123 automated tests       | ✅      |
| Existing 778 tests intact | ✅      |
| Read-only guarantee       | ✅      |
| No schema changes         | ✅      |
| No domain modifications   | ✅      |
| No business logic changes | ✅      |

---

# 22. Extension Points Left for Future Work

BT-106 deliberately leaves clean extension points.

### New report templates

```text
templates.py
     ↓
New template registration
```

### New export formats

```text
New Exporter implementation
```

### Future capabilities

```text
PDF → Email delivery
PDF → Cloud storage
PDF → Digital signature
Hospital / clinic branding
Multi-language reports
Doctor notes and annotations
```

These can be introduced without redesigning the reporting architecture.

---

# 23. Final Before → After Summary

## Before BT-106

Anveksha could:

```text
SCREEN
  ↓
ASSESS
  ↓
GENERATE AI INSIGHTS
  ↓
PROVIDE RECOMMENDATIONS
  ↓
DISPLAY ANALYTICS
```

But there was no dedicated reporting abstraction.

## BT-106

Introduced:

```text
Immutable Report Model
        +
Domain → Report Transformation
        +
Formatting Layer
        +
Template Registry
        +
JSON Exporter
        +
CSV Exporter
        +
PDF Exporter
        +
Report Service
        +
Report API
        +
123 Dedicated Tests
```

## After BT-106

Anveksha can now:

```text
SCREEN
  ↓
ASSESS
  ↓
GENERATE AI INSIGHTS
  ↓
GENERATE RECOMMENDATIONS
  ↓
BUILD IMMUTABLE HEALTH REPORT
  ↓
FORMAT
  ↓
EXPORT
  ├── JSON
  ├── CSV
  └── PDF
  ↓
SERVE THROUGH REPORT API
```

### Final Engineering Result

**BT-106 successfully transformed Anveksha from a system that could generate and display screening results into a system capable of producing stable, reusable, portable health-report artifacts — while preserving the existing domain model, business logic, database schema, API contracts, and 778-test baseline.**

**M6 — Reports & Export: COMPLETE.**
``````markdown
# BT-106 Implementation Report — M6 Reports & Export

## Ticket Information

- **Ticket:** BT-106
- **Milestone:** M6 — Reports & Export
- **Project:** Aryntra Anveksha — AI-Powered Health Screening & Insight Platform
- **Status:** Complete

---

## Objective

Transform any completed health screening into a stable, professional, exportable health report that can be consumed by APIs, applications, users, clinicians, and future integrations — without modifying existing domain models, business logic, database schema, or existing API contracts.

---

# 1. What Existed Before BT-106

By the end of M5, Aryntra Anveksha already had a functional screening and AI pipeline with dashboard and analytics capabilities.

The existing flow was:

```text
Patient
  ↓
Screening Session
  ↓
Questions / Responses
  ↓
Deterministic Risk Assessment
  ↓
AI Assessment
  ↓
Recommendations
  ↓
Combined Screening Result
  ↓
Dashboard / Analytics
```

The system could successfully perform screening, calculate deterministic risk, generate AI assessment, provide recommendations, and expose the resulting information through the existing application.

However, there was no dedicated reporting subsystem.

The following capabilities did not exist:

* Report domain or DTO layer
* Report transformation layer
* Report formatting layer
* Report template registry
* Export engine
* Report orchestration service
* Dedicated Report API
* Report-specific automated test suite

Therefore, the system could generate and display health information, but it could not transform a completed screening into a stable, reusable, portable health-report artifact.

The missing abstraction was essentially:

```text
Screening Result
      ↓
   ????
      ↓
Professional Health Report
```

BT-106 was created to solve this gap.

---

# 2. Problem BT-106 Was Designed to Solve

The central problem was not simply:

> "How do we generate a PDF?"

The actual problem was:

> **How do we create a stable reporting abstraction around the existing screening system without coupling reporting to the domain model or changing existing behaviour?**

The report needed to be:

* Structured
* Immutable
* Read-only
* Reusable
* Exportable
* Template-driven
* API-accessible
* Extensible
* Independent from the existing domain model

The same report should be capable of producing multiple representations:

```text
                 HealthReport
                     │
          ┌──────────┼──────────┐
          ↓          ↓          ↓
         JSON       CSV        PDF
```

The report itself should remain the canonical representation.

---

# 3. Architectural Decision

Instead of modifying existing screening entities to become report objects, BT-106 introduced a dedicated reporting layer around the existing system.

The resulting architecture became:

```text
Existing Domain
      ↓
Completed Screening
      ↓
Report Builder
      ↓
Immutable HealthReport DTO
      ↓
 ┌────┴─────┐
 ↓          ↓
Formatter  Exporter
              │
       ┌──────┼──────┐
       ↓      ↓      ↓
      JSON   CSV    PDF
              │
              ↓
        Report Service
              │
              ↓
          REST API
```

This created a clean separation between:

```text
Health Screening Domain
        ≠
Reporting System
```

The reporting system consumes existing domain information but does not redefine the domain.

---

# 4. What Was Implemented

## 4.1 Immutable Report Model

A dedicated immutable report model was introduced.

The report system contains:

* `ReportHeader`
* `PatientInformation`
* `ScreeningSummary`
* `AssessmentSummary`
* `AIInsights`
* `RecommendationItem`
* `RecommendationSection`

with:

* `HealthReport`

as the root report object.

The structure is:

```text
HealthReport
├── header
├── patient
├── screening
├── assessment
├── ai_insights
├── recommendations
└── disclaimer
```

All report objects use `frozen=True`.

Collection fields use tuples rather than mutable lists.

This establishes the report as a **snapshot**.

Generating a report cannot accidentally mutate:

* Patient state
* Screening state
* Assessment state
* AI insight state
* Recommendation state

---

# 5. Domain → Report Transformation

A dedicated builder layer was introduced.

Instead of allowing exporters to directly understand domain entities, the system now performs:

```text
Existing Domain Entities
        ↓
Report Builders
        ↓
Report DTOs
        ↓
HealthReport
```

This creates a stable transformation boundary.

The reporting representation can therefore evolve independently from:

* Patient
* ScreeningSession
* Assessment
* Recommendation
* AI domain structures

This was an important architectural decision because future report changes should not require changes to the underlying health-screening domain.

---

# 6. Formatting Layer

A dedicated formatter layer was introduced for presentation-oriented transformations.

Responsibilities include:

```text
datetime
    ↓
display string

risk score
    ↓
display value

duration
    ↓
human-readable duration

confidence
    ↓
display representation
```

The formatter keeps presentation concerns outside the domain layer.

This prevents report-specific formatting decisions from leaking into core screening logic.

---

# 7. Template System

A report template registry was introduced.

The reporting architecture supports multiple templates without requiring the export system to be redesigned.

The initial structure supports:

```text
Default Template
Summary Template
Clinical Template
```

and leaves room for future specialised templates such as:

```text
Hospital Branding
Clinic Branding
Specialised Clinical Report
Organisation-specific Report
```

The template system therefore becomes an extension point rather than a hardcoded presentation layer.

---

# 8. Export Layer

Three export engines were implemented:

```text
JSONExporter
CSVExporter
PDFExporter
```

All three consume the same immutable `HealthReport`.

```text
                 HealthReport
                     │
          ┌──────────┼──────────┐
          ↓          ↓          ↓
       JSONExporter CSVExporter PDFExporter
          ↓          ↓          ↓
        JSON        CSV        PDF
```

This ensures:

> **Formats are outputs, not separate sources of truth.**

The canonical representation remains `HealthReport`.

---

# 9. Report Service

A dedicated `ReportService` was introduced to orchestrate the complete reporting process.

The flow is:

```text
Screening ID
    ↓
Load completed screening
    ↓
Build report
    ↓
Apply template
    ↓
Format
    ↓
Export
    ↓
Return bytes / data
```

This prevents API endpoints from needing to understand:

* domain transformation
* report construction
* formatting
* template selection
* exporter implementation

The service becomes the central reporting orchestration boundary.

---

# 10. Report API

A dedicated API router was introduced:

```text
backend/api/reports.py
```

Four reporting endpoints were implemented.

This gives consumers a proper reporting interface instead of requiring them to reconstruct reports manually from screening APIs.

The reporting system therefore became a first-class application capability.

---

# 11. Problems Encountered During Implementation

## Problem 1 — Dataclass Serialization With datetime Values

### What Happened

The first JSON serialization implementation used:

```python
dataclasses.asdict()
```

followed by:

```python
json.dumps()
```

The resulting dictionary still contained `datetime` objects.

The pipeline therefore became:

```text
HealthReport
    ↓
dataclasses.asdict()
    ↓
Nested Dictionary
    ↓
datetime still present
    ↓
json.dumps()
    ↓
TypeError
```

### Root Cause

`dataclasses.asdict()` recursively converts dataclass objects, but it does not automatically convert `datetime` values into JSON-compatible strings.

### Fix

The `asdict()` approach was removed.

The serializer was rewritten to recursively inspect dataclass fields using:

```python
dataclasses.fields()
```

and:

```python
getattr()
```

Values are processed according to their actual type.

`datetime` values are explicitly converted to ISO-format strings.

The corrected pipeline became:

```text
Dataclass
    ↓
Inspect fields
    ↓
Recursive serialization
    ↓
datetime → ISO string
    ↓
JSON
```

This produced deterministic and JSON-compatible serialization.

---

# 12. Problem 2 — Incorrect Summary-Size Test

### What Happened

A test attempted to prove that the summary report was smaller than the full report by comparing the number of top-level keys:

```python
len(summary.keys()) < len(full.keys())
```

The test failed.

### Root Cause

The assumption was incorrect.

The full report is deeply nested:

```text
header
patient
screening
assessment
ai_insights
recommendations
disclaimer
```

while the summary report is intentionally flat and contains scalar fields.

Therefore, top-level key count is not a meaningful measure of structural size.

### Fix

The test was replaced with two tests:

```text
test_summary_is_flat_not_nested
test_summary_values_are_scalars
```

These tests validate the actual contract instead of an accidental implementation detail.

This was correctly treated as a **test specification problem**, not a production-code problem.

---

# 13. Problem 3 — Existing API Infrastructure Accidentally Overwritten

### What Happened

During file generation, the existing:

```text
backend/api/__init__.py
```

was accidentally overwritten with an empty string.

The existing application relied on that file to export existing routers.

This caused existing API tests to fail with:

```text
ImportError
```

and temporarily broke:

```text
34 existing API tests
```

### Root Cause

The PowerShell file-writing process treated an existing tracked file as though it were a new file.

### Fix

The original file was restored from Git:

```powershell
git checkout HEAD -- api/__init__.py
```

The existing router exports were recovered.

The new report router was then registered directly in `app.py` instead of modifying the existing `__init__.py` export structure.

### Engineering Lesson

Existing tracked files must never be overwritten with an empty string unless that change is intentional.

This became especially important because PowerShell automation was heavily used during implementation.

---

# 14. Problem 4 — Deprecated datetime API

### What Happened

The initial implementation used:

```python
datetime.utcnow()
```

Python 3.12+ deprecates this API.

### Fix

A dedicated helper was introduced:

```python
def _now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)
```

This:

1. Uses the modern timezone-aware API.
2. Removes timezone information afterward to remain compatible with the project's existing naive datetime representation.

Therefore, timestamp generation was modernised without forcing a broad datetime representation change across the existing system.

---

# 15. Problem 5 — ResourceWarning

### What Happened

The full test suite showed:

```text
ResourceWarning:
unclosed database in <sqlite3.Connection object>
```

### Investigation

The warning was traced to the pre-existing SQLite test infrastructure.

The reporting module does not directly create database connections.

### Resolution

The issue was documented as a separate connection-lifecycle cleanup item.

No unrelated changes were introduced into BT-106.

This prevented scope expansion and kept M6 focused on reporting.

---

# 16. Files Created

## Reporting Module

```text
backend/reports/__init__.py
backend/reports/dto.py
backend/reports/formatter.py
backend/reports/builders.py
backend/reports/templates.py
backend/reports/exporters.py
backend/reports/report_service.py
```

## API

```text
backend/api/reports.py
```

## Tests

```text
backend/testing/test_reports/conftest.py
backend/testing/test_reports/test_builder.py
backend/testing/test_reports/test_formatter.py
backend/testing/test_reports/test_export.py
backend/testing/test_reports/test_service.py
backend/testing/test_reports/test_api.py
```

**Total: 1,416 lines across 14 files.**

---

# 17. What Deliberately Did Not Change

BT-106 was intentionally implemented without modifying:

```text
Domain model
Database schema
Screening business logic
Existing API contracts
Core scoring engine
AI engine behaviour
```

The reporting layer sits around these capabilities.

The architectural boundary is:

```text
Existing Anveksha
       │
       ▼
Completed Screening
       │
       ▼
Reporting Layer
```

rather than embedding reporting logic inside the existing domain.

This prevented unnecessary coupling and protected the existing system from regression.

---

# 18. What Exists After BT-106

After M6, Anveksha has a complete reporting subsystem:

```text
backend/
│
├── reports/
│   ├── __init__.py
│   ├── dto.py
│   ├── formatter.py
│   ├── builders.py
│   ├── templates.py
│   ├── exporters.py
│   └── report_service.py
│
├── api/
│   └── reports.py
│
└── testing/
    └── test_reports/
        ├── conftest.py
        ├── test_builder.py
        ├── test_formatter.py
        ├── test_export.py
        ├── test_service.py
        └── test_api.py
```

The system can now take a completed screening and produce a stable report artifact.

---

# 19. End-to-End Capability After BT-106

Before:

```text
Screening
   ↓
Assessment
   ↓
API Result
   ↓
Dashboard
```

After:

```text
Completed Screening
       ↓
Report Builder
       ↓
Immutable HealthReport
       ↓
   ┌───┼────┐
   ↓   ↓    ↓
 JSON CSV  PDF
       ↓
 Report API
```

The completed screening is therefore no longer merely an API response.

It can now become a **portable health-report artifact**.

---

# 20. Baseline and Final Outcome

| Metric                      | Value |
| --------------------------- | ----: |
| Tests passing before BT-106 |   778 |
| New tests added             |   123 |
| Tests passing after BT-106  |   901 |
| Regressions introduced      |     0 |

Final verification:

```text
BT-106 tests:       123 passed
Existing tests:     778 passed
──────────────────────────────
Total:              901 passed

Failures:           0
Regressions:        0
```

---

# 21. Definition of Done

| Capability                | Status |
| ------------------------- | ------ |
| Report service            | ✅      |
| Immutable report DTOs     | ✅      |
| JSON export               | ✅      |
| CSV export                | ✅      |
| PDF export                | ✅      |
| Formatter layer           | ✅      |
| Template registry         | ✅      |
| REST API                  | ✅      |
| 123 automated tests       | ✅      |
| Existing 778 tests intact | ✅      |
| Read-only guarantee       | ✅      |
| No schema changes         | ✅      |
| No domain modifications   | ✅      |
| No business logic changes | ✅      |

---

# 22. Extension Points Left for Future Work

BT-106 deliberately leaves clean extension points.

### New report templates

```text
templates.py
     ↓
New template registration
```

### New export formats

```text
New Exporter implementation
```

### Future capabilities

```text
PDF → Email delivery
PDF → Cloud storage
PDF → Digital signature
Hospital / clinic branding
Multi-language reports
Doctor notes and annotations
```

These can be introduced without redesigning the reporting architecture.

---

# 23. Final Before → After Summary

## Before BT-106

Anveksha could:

```text
SCREEN
  ↓
ASSESS
  ↓
GENERATE AI INSIGHTS
  ↓
PROVIDE RECOMMENDATIONS
  ↓
DISPLAY ANALYTICS
```

But there was no dedicated reporting abstraction.

## BT-106

Introduced:

```text
Immutable Report Model
        +
Domain → Report Transformation
        +
Formatting Layer
        +
Template Registry
        +
JSON Exporter
        +
CSV Exporter
        +
PDF Exporter
        +
Report Service
        +
Report API
        +
123 Dedicated Tests
```

## After BT-106

Anveksha can now:

```text
SCREEN
  ↓
ASSESS
  ↓
GENERATE AI INSIGHTS
  ↓
GENERATE RECOMMENDATIONS
  ↓
BUILD IMMUTABLE HEALTH REPORT
  ↓
FORMAT
  ↓
EXPORT
  ├── JSON
  ├── CSV
  └── PDF
  ↓
SERVE THROUGH REPORT API
```

### Final Engineering Result

**BT-106 successfully transformed Anveksha from a system that could generate and display screening results into a system capable of producing stable, reusable, portable health-report artifacts — while preserving the existing domain model, business logic, database schema, API contracts, and 778-test baseline.**

**M6 — Reports & Export: COMPLETE.**
``````markdown
# BT-106 Implementation Report — M6 Reports & Export

## Ticket Information

- **Ticket:** BT-106
- **Milestone:** M6 — Reports & Export
- **Project:** Aryntra Anveksha — AI-Powered Health Screening & Insight Platform
- **Status:** Complete

---

## Objective

Transform any completed health screening into a stable, professional, exportable health report that can be consumed by APIs, applications, users, clinicians, and future integrations — without modifying existing domain models, business logic, database schema, or existing API contracts.

---

# 1. What Existed Before BT-106

By the end of M5, Aryntra Anveksha already had a functional screening and AI pipeline with dashboard and analytics capabilities.

The existing flow was:

```text
Patient
  ↓
Screening Session
  ↓
Questions / Responses
  ↓
Deterministic Risk Assessment
  ↓
AI Assessment
  ↓
Recommendations
  ↓
Combined Screening Result
  ↓
Dashboard / Analytics
```

The system could successfully perform screening, calculate deterministic risk, generate AI assessment, provide recommendations, and expose the resulting information through the existing application.

However, there was no dedicated reporting subsystem.

The following capabilities did not exist:

* Report domain or DTO layer
* Report transformation layer
* Report formatting layer
* Report template registry
* Export engine
* Report orchestration service
* Dedicated Report API
* Report-specific automated test suite

Therefore, the system could generate and display health information, but it could not transform a completed screening into a stable, reusable, portable health-report artifact.

The missing abstraction was essentially:

```text
Screening Result
      ↓
   ????
      ↓
Professional Health Report
```

BT-106 was created to solve this gap.

---

# 2. Problem BT-106 Was Designed to Solve

The central problem was not simply:

> "How do we generate a PDF?"

The actual problem was:

> **How do we create a stable reporting abstraction around the existing screening system without coupling reporting to the domain model or changing existing behaviour?**

The report needed to be:

* Structured
* Immutable
* Read-only
* Reusable
* Exportable
* Template-driven
* API-accessible
* Extensible
* Independent from the existing domain model

The same report should be capable of producing multiple representations:

```text
                 HealthReport
                     │
          ┌──────────┼──────────┐
          ↓          ↓          ↓
         JSON       CSV        PDF
```

The report itself should remain the canonical representation.

---

# 3. Architectural Decision

Instead of modifying existing screening entities to become report objects, BT-106 introduced a dedicated reporting layer around the existing system.

The resulting architecture became:

```text
Existing Domain
      ↓
Completed Screening
      ↓
Report Builder
      ↓
Immutable HealthReport DTO
      ↓
 ┌────┴─────┐
 ↓          ↓
Formatter  Exporter
              │
       ┌──────┼──────┐
       ↓      ↓      ↓
      JSON   CSV    PDF
              │
              ↓
        Report Service
              │
              ↓
          REST API
```

This created a clean separation between:

```text
Health Screening Domain
        ≠
Reporting System
```

The reporting system consumes existing domain information but does not redefine the domain.

---

# 4. What Was Implemented

## 4.1 Immutable Report Model

A dedicated immutable report model was introduced.

The report system contains:

* `ReportHeader`
* `PatientInformation`
* `ScreeningSummary`
* `AssessmentSummary`
* `AIInsights`
* `RecommendationItem`
* `RecommendationSection`

with:

* `HealthReport`

as the root report object.

The structure is:

```text
HealthReport
├── header
├── patient
├── screening
├── assessment
├── ai_insights
├── recommendations
└── disclaimer
```

All report objects use `frozen=True`.

Collection fields use tuples rather than mutable lists.

This establishes the report as a **snapshot**.

Generating a report cannot accidentally mutate:

* Patient state
* Screening state
* Assessment state
* AI insight state
* Recommendation state

---

# 5. Domain → Report Transformation

A dedicated builder layer was introduced.

Instead of allowing exporters to directly understand domain entities, the system now performs:

```text
Existing Domain Entities
        ↓
Report Builders
        ↓
Report DTOs
        ↓
HealthReport
```

This creates a stable transformation boundary.

The reporting representation can therefore evolve independently from:

* Patient
* ScreeningSession
* Assessment
* Recommendation
* AI domain structures

This was an important architectural decision because future report changes should not require changes to the underlying health-screening domain.

---

# 6. Formatting Layer

A dedicated formatter layer was introduced for presentation-oriented transformations.

Responsibilities include:

```text
datetime
    ↓
display string

risk score
    ↓
display value

duration
    ↓
human-readable duration

confidence
    ↓
display representation
```

The formatter keeps presentation concerns outside the domain layer.

This prevents report-specific formatting decisions from leaking into core screening logic.

---

# 7. Template System

A report template registry was introduced.

The reporting architecture supports multiple templates without requiring the export system to be redesigned.

The initial structure supports:

```text
Default Template
Summary Template
Clinical Template
```

and leaves room for future specialised templates such as:

```text
Hospital Branding
Clinic Branding
Specialised Clinical Report
Organisation-specific Report
```

The template system therefore becomes an extension point rather than a hardcoded presentation layer.

---

# 8. Export Layer

Three export engines were implemented:

```text
JSONExporter
CSVExporter
PDFExporter
```

All three consume the same immutable `HealthReport`.

```text
                 HealthReport
                     │
          ┌──────────┼──────────┐
          ↓          ↓          ↓
       JSONExporter CSVExporter PDFExporter
          ↓          ↓          ↓
        JSON        CSV        PDF
```

This ensures:

> **Formats are outputs, not separate sources of truth.**

The canonical representation remains `HealthReport`.

---

# 9. Report Service

A dedicated `ReportService` was introduced to orchestrate the complete reporting process.

The flow is:

```text
Screening ID
    ↓
Load completed screening
    ↓
Build report
    ↓
Apply template
    ↓
Format
    ↓
Export
    ↓
Return bytes / data
```

This prevents API endpoints from needing to understand:

* domain transformation
* report construction
* formatting
* template selection
* exporter implementation

The service becomes the central reporting orchestration boundary.

---

# 10. Report API

A dedicated API router was introduced:

```text
backend/api/reports.py
```

Four reporting endpoints were implemented.

This gives consumers a proper reporting interface instead of requiring them to reconstruct reports manually from screening APIs.

The reporting system therefore became a first-class application capability.

---

# 11. Problems Encountered During Implementation

## Problem 1 — Dataclass Serialization With datetime Values

### What Happened

The first JSON serialization implementation used:

```python
dataclasses.asdict()
```

followed by:

```python
json.dumps()
```

The resulting dictionary still contained `datetime` objects.

The pipeline therefore became:

```text
HealthReport
    ↓
dataclasses.asdict()
    ↓
Nested Dictionary
    ↓
datetime still present
    ↓
json.dumps()
    ↓
TypeError
```

### Root Cause

`dataclasses.asdict()` recursively converts dataclass objects, but it does not automatically convert `datetime` values into JSON-compatible strings.

### Fix

The `asdict()` approach was removed.

The serializer was rewritten to recursively inspect dataclass fields using:

```python
dataclasses.fields()
```

and:

```python
getattr()
```

Values are processed according to their actual type.

`datetime` values are explicitly converted to ISO-format strings.

The corrected pipeline became:

```text
Dataclass
    ↓
Inspect fields
    ↓
Recursive serialization
    ↓
datetime → ISO string
    ↓
JSON
```

This produced deterministic and JSON-compatible serialization.

---

# 12. Problem 2 — Incorrect Summary-Size Test

### What Happened

A test attempted to prove that the summary report was smaller than the full report by comparing the number of top-level keys:

```python
len(summary.keys()) < len(full.keys())
```

The test failed.

### Root Cause

The assumption was incorrect.

The full report is deeply nested:

```text
header
patient
screening
assessment
ai_insights
recommendations
disclaimer
```

while the summary report is intentionally flat and contains scalar fields.

Therefore, top-level key count is not a meaningful measure of structural size.

### Fix

The test was replaced with two tests:

```text
test_summary_is_flat_not_nested
test_summary_values_are_scalars
```

These tests validate the actual contract instead of an accidental implementation detail.

This was correctly treated as a **test specification problem**, not a production-code problem.

---

# 13. Problem 3 — Existing API Infrastructure Accidentally Overwritten

### What Happened

During file generation, the existing:

```text
backend/api/__init__.py
```

was accidentally overwritten with an empty string.

The existing application relied on that file to export existing routers.

This caused existing API tests to fail with:

```text
ImportError
```

and temporarily broke:

```text
34 existing API tests
```

### Root Cause

The PowerShell file-writing process treated an existing tracked file as though it were a new file.

### Fix

The original file was restored from Git:

```powershell
git checkout HEAD -- api/__init__.py
```

The existing router exports were recovered.

The new report router was then registered directly in `app.py` instead of modifying the existing `__init__.py` export structure.

### Engineering Lesson

Existing tracked files must never be overwritten with an empty string unless that change is intentional.

This became especially important because PowerShell automation was heavily used during implementation.

---

# 14. Problem 4 — Deprecated datetime API

### What Happened

The initial implementation used:

```python
datetime.utcnow()
```

Python 3.12+ deprecates this API.

### Fix

A dedicated helper was introduced:

```python
def _now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)
```

This:

1. Uses the modern timezone-aware API.
2. Removes timezone information afterward to remain compatible with the project's existing naive datetime representation.

Therefore, timestamp generation was modernised without forcing a broad datetime representation change across the existing system.

---

# 15. Problem 5 — ResourceWarning

### What Happened

The full test suite showed:

```text
ResourceWarning:
unclosed database in <sqlite3.Connection object>
```

### Investigation

The warning was traced to the pre-existing SQLite test infrastructure.

The reporting module does not directly create database connections.

### Resolution

The issue was documented as a separate connection-lifecycle cleanup item.

No unrelated changes were introduced into BT-106.

This prevented scope expansion and kept M6 focused on reporting.

---

# 16. Files Created

## Reporting Module

```text
backend/reports/__init__.py
backend/reports/dto.py
backend/reports/formatter.py
backend/reports/builders.py
backend/reports/templates.py
backend/reports/exporters.py
backend/reports/report_service.py
```

## API

```text
backend/api/reports.py
```

## Tests

```text
backend/testing/test_reports/conftest.py
backend/testing/test_reports/test_builder.py
backend/testing/test_reports/test_formatter.py
backend/testing/test_reports/test_export.py
backend/testing/test_reports/test_service.py
backend/testing/test_reports/test_api.py
```

**Total: 1,416 lines across 14 files.**

---

# 17. What Deliberately Did Not Change

BT-106 was intentionally implemented without modifying:

```text
Domain model
Database schema
Screening business logic
Existing API contracts
Core scoring engine
AI engine behaviour
```

The reporting layer sits around these capabilities.

The architectural boundary is:

```text
Existing Anveksha
       │
       ▼
Completed Screening
       │
       ▼
Reporting Layer
```

rather than embedding reporting logic inside the existing domain.

This prevented unnecessary coupling and protected the existing system from regression.

---

# 18. What Exists After BT-106

After M6, Anveksha has a complete reporting subsystem:

```text
backend/
│
├── reports/
│   ├── __init__.py
│   ├── dto.py
│   ├── formatter.py
│   ├── builders.py
│   ├── templates.py
│   ├── exporters.py
│   └── report_service.py
│
├── api/
│   └── reports.py
│
└── testing/
    └── test_reports/
        ├── conftest.py
        ├── test_builder.py
        ├── test_formatter.py
        ├── test_export.py
        ├── test_service.py
        └── test_api.py
```

The system can now take a completed screening and produce a stable report artifact.

---

# 19. End-to-End Capability After BT-106

Before:

```text
Screening
   ↓
Assessment
   ↓
API Result
   ↓
Dashboard
```

After:

```text
Completed Screening
       ↓
Report Builder
       ↓
Immutable HealthReport
       ↓
   ┌───┼────┐
   ↓   ↓    ↓
 JSON CSV  PDF
       ↓
 Report API
```

The completed screening is therefore no longer merely an API response.

It can now become a **portable health-report artifact**.

---

# 20. Baseline and Final Outcome

| Metric                      | Value |
| --------------------------- | ----: |
| Tests passing before BT-106 |   778 |
| New tests added             |   123 |
| Tests passing after BT-106  |   901 |
| Regressions introduced      |     0 |

Final verification:

```text
BT-106 tests:       123 passed
Existing tests:     778 passed
──────────────────────────────
Total:              901 passed

Failures:           0
Regressions:        0
```

---

# 21. Definition of Done

| Capability                | Status |
| ------------------------- | ------ |
| Report service            | ✅      |
| Immutable report DTOs     | ✅      |
| JSON export               | ✅      |
| CSV export                | ✅      |
| PDF export                | ✅      |
| Formatter layer           | ✅      |
| Template registry         | ✅      |
| REST API                  | ✅      |
| 123 automated tests       | ✅      |
| Existing 778 tests intact | ✅      |
| Read-only guarantee       | ✅      |
| No schema changes         | ✅      |
| No domain modifications   | ✅      |
| No business logic changes | ✅      |

---

# 22. Extension Points Left for Future Work

BT-106 deliberately leaves clean extension points.

### New report templates

```text
templates.py
     ↓
New template registration
```

### New export formats

```text
New Exporter implementation
```

### Future capabilities

```text
PDF → Email delivery
PDF → Cloud storage
PDF → Digital signature
Hospital / clinic branding
Multi-language reports
Doctor notes and annotations
```

These can be introduced without redesigning the reporting architecture.

---

# 23. Final Before → After Summary

## Before BT-106

Anveksha could:

```text
SCREEN
  ↓
ASSESS
  ↓
GENERATE AI INSIGHTS
  ↓
PROVIDE RECOMMENDATIONS
  ↓
DISPLAY ANALYTICS
```

But there was no dedicated reporting abstraction.

## BT-106

Introduced:

```text
Immutable Report Model
        +
Domain → Report Transformation
        +
Formatting Layer
        +
Template Registry
        +
JSON Exporter
        +
CSV Exporter
        +
PDF Exporter
        +
Report Service
        +
Report API
        +
123 Dedicated Tests
```

## After BT-106

Anveksha can now:

```text
SCREEN
  ↓
ASSESS
  ↓
GENERATE AI INSIGHTS
  ↓
GENERATE RECOMMENDATIONS
  ↓
BUILD IMMUTABLE HEALTH REPORT
  ↓
FORMAT
  ↓
EXPORT
  ├── JSON
  ├── CSV
  └── PDF
  ↓
SERVE THROUGH REPORT API
```

### Final Engineering Result

**BT-106 successfully transformed Anveksha from a system that could generate and display screening results into a system capable of producing stable, reusable, portable health-report artifacts — while preserving the existing domain model, business logic, database schema, API contracts, and 778-test baseline.**

**M6 — Reports & Export: COMPLETE.**
```