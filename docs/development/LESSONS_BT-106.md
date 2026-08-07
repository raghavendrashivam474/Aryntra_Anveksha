\# BT-106 — Engineering Lessons



\*\*Project:\*\* Aryntra Anveksha  

\*\*Milestone:\*\* M6 — Reports \& Export  

\*\*Status:\*\* Locked



\---



\# Purpose



This document records the engineering lessons discovered while implementing

BT-106 so future milestones can build on them rather than rediscovering the

same issues.



\---



\# Lesson 1 — Always Write UTF-8 Explicitly



\## Problem



PowerShell here-strings inherited the Windows-1252 console code page.



Unicode characters such as em-dashes (`—`) were written as invalid UTF-8 bytes,

causing Python source files to fail during import.



\## Resolution



Always write source files using:



```powershell

$utf8 = New-Object System.Text.UTF8Encoding($false)

\[System.IO.File]::WriteAllText($path, $content, $utf8)

```



Avoid smart quotes and non-ASCII punctuation in generated Python source.



\---



\# Lesson 2 — Never Trust dataclasses.asdict() for JSON



`dataclasses.asdict()` leaves nested `datetime` objects unchanged.



Always recursively serialise dataclass fields before calling `json.dumps()`.



The exporter should own serialisation rather than relying on `asdict()`.



\---



\# Lesson 3 — Reports Are Read-Only



The reporting layer is an analytics consumer.



It must never:



\- create records

\- update records

\- delete records

\- invoke AI

\- recalculate business logic



Reports only assemble existing information.



\---



\# Lesson 4 — Repository Layer Is the Boundary



All report generation must obtain data exclusively through repositories.



No direct SQLAlchemy queries should appear inside:



\- report\_service.py

\- builders.py

\- exporters.py



This keeps reports independent of persistence.



\---



\# Lesson 5 — Frozen DTOs Prevent Accidental Mutation



Report DTOs use immutable dataclasses.



Collections should also be immutable (`tuple`) wherever practical.



Reports represent snapshots of completed screenings.



\---



\# Lesson 6 — Templates Control Presentation



Business data and presentation remain separated.



Adding a new report format should require only:



\- a new template

\- optional exporter adjustments



Existing services should remain unchanged.



\---



\# Lesson 7 — Exporters Must Be Replaceable



Each exporter should expose a single export interface.



Future implementations (ReportLab, WeasyPrint, Excel, cloud storage) should

replace exporter internals without affecting services or APIs.



\---



\# Lesson 8 — Summary Endpoints Should Remain Flat



Summary APIs are designed for dashboards and quick previews.



They should expose scalar values only.



Nested report sections belong to the full report endpoint.



\---



\# Lesson 9 — Existing Modules Are Stable



BT-106 introduced reporting without modifying:



\- Domain Layer

\- Database Schema

\- Repository Contracts

\- Screening Workflow

\- AI Engine



Future milestones should continue extending rather than redesigning these

components.



\---



\# Lesson 10 — Regression Safety



Every milestone must preserve the existing test suite.



Current baseline:



```

901 tests

0 failures

0 regressions

```



No milestone is considered complete unless the full suite passes.



\---



\# Locked Decisions



The following architectural decisions are considered stable:



\- Reporting remains read-only.

\- Repositories remain the only data access layer.

\- Exporters are modular and swappable.

\- DTOs remain immutable.

\- Templates define presentation.

\- APIs expose reports without changing business logic.



Future work should extend these decisions rather than replacing them.



\---



\# Baseline



\*\*Version:\*\* v0.6.0 (Reports \& Export)



\*\*Milestone:\*\* M6 — Complete



This document serves as the engineering baseline for all future reporting,

export, and document-generation work within Aryntra Anveksha.

