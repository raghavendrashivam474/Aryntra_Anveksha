# M7 Integration Lessons

## Milestone

M7 — Advanced AI & Health Insights

## Purpose

This document records the architectural integration lessons discovered while
connecting the existing AI screening capability with the established Anveksha
screening workflow.

The purpose is to preserve the reasoning behind integration decisions and to
help future developers extend the system without unintentionally breaking
existing service or API contracts.

---

## Existing Architecture Before M7 Integration

Before M7 integration work began, Anveksha already contained a working
deterministic screening workflow and an independently implemented AI screening
layer.

The deterministic workflow was responsible for:

```text
Patient Responses
        ↓
Deterministic Scoring
        ↓
Risk Assessment
        ↓
Recommendations
        ↓
Screening Completion

```

The AI layer already provided:

```text
Screening Context
        ↓
Prompt Builder
        ↓
AI Provider
        ↓
Response Parser
        ↓
AIAssessmentResult

```

Supported AI providers included:

* Ollama


* OpenAI


* Mock provider



However, these two paths were not yet fully integrated at the
`complete_screening()` / API response boundary.

---

## 1. Understand Existing Boundaries Before Integrating New Capabilities

### Initial Situation

The M7 objective required the existing AI capability to become part of the
screening result.

The initial implementation approach assumed that the AI result could simply
replace or reshape the existing screening service result.

This exposed several existing contracts that had not been fully accounted for.

### Existing Service Behaviour

`complete_screening()` returned a raw dictionary containing:

* session


* assessment


* recommendations



The API endpoint consumed this result and manually assembled its response.

### Existing AI Behaviour

The AI subsystem independently produced an AIAssessmentResult containing
fields such as:

* ai_summary


* ai_confidence


* ai_reasoning


* ai_observations


* ai_provider


* ai_model


* available



### Lesson

The existence of a new domain abstraction does not automatically justify
replacing an established service boundary.

Before integration, map:

```text
Existing Service
       ↓
Existing Consumers
       ↓
Existing API
       ↓
Existing Tests
       ↓
New Capability

```

Only after understanding these relationships should the integration boundary
be changed.

### Principle

> Integrate new capabilities around established boundaries before deciding
> whether those boundaries themselves need to change.
> 
> 

---

## 2. Service Contract Changes Must Be Intentional

### Problem Encountered

The initial M7 integration changed `complete_screening()` from returning its
established dictionary structure to returning a `CombinedScreeningResult`.

This caused existing service tests to fail because they expected the previous
contract.

### What This Revealed

The new `CombinedScreeningResult` abstraction was technically valid, but
introducing it directly at the service boundary changed observable behaviour.

The issue was therefore not simply a type mismatch.

It was a **service contract evolution problem**.

### Correct Decision Process

When introducing a new domain representation, determine first whether the
existing service contract must change.

Possible approaches include:

#### Approach A — Preserve the existing contract

Keep:

```text
complete_screening()
        ↓
existing dictionary

```

and introduce the new abstraction internally.

#### Approach B — Intentionally migrate the contract

Change:

```text
complete_screening()
        ↓
CombinedScreeningResult

```

but explicitly update:

* service tests


* API consumers


* API schemas


* API tests


* frontend consumers


* documentation



The important requirement is that the choice must be intentional.

### Principle

> A new internal abstraction should not accidentally become a breaking
> service contract change.
> 
> 

---

## 3. API Contract Evolution Must Be Explicit

### Existing Behaviour

The API previously exposed a response containing established top-level
structures such as:

* session


* assessment


* recommendations



The M7 integration introduced a new combined representation.

### Problem

Changing the underlying service result also changed the API response shape.

Existing API tests failed because they were written against the previous
response contract.

### Lesson

The API is a separate architectural boundary from the service layer.

A service refactor should not accidentally determine the external API shape.

The intended flow should be:

```text
Domain Model
      ↓
Application / Service Result
      ↓
API Schema
      ↓
HTTP Response

```

The API schema should explicitly decide how internal domain structures are
exposed.

### Principle

> Internal domain evolution and external API evolution should be related,
> but they should not be treated as the same change.
> 
> 

---

## 4. AI Must Remain an Augmentation Layer

### Existing Design Principle

The deterministic screening engine remains the source of truth for the
screening assessment.

AI provides additional interpretation and recommendations.

The AI layer must therefore not replace:

* deterministic scoring


* risk classification


* existing assessment logic


* existing recommendation generation



### Intended Integration

The conceptual target is:

```text
Patient Responses
        ↓
Deterministic Screening
        │
        ├───────────────┐
        │               │
        ▼               ▼
Risk Assessment      AI Analysis
        │               │
        │               ▼
        │        AIAssessmentResult
        │               │
        └───────┬───────┘
                ▼
        Combined Result

```

The combined result should preserve the deterministic assessment while adding
AI-generated information.

### Failure Behaviour

If AI fails:

```text
AI Failure
    ↓
AI unavailable
    ↓
Deterministic assessment preserved
    ↓
Screening still succeeds

```

This principle established in M4 must remain unchanged during M7 integration.

### Principle

> AI may enrich the screening result, but it must never become a single point
> of failure for the screening workflow.
> 
> 

---

## 5. Integration Should Be Performed Incrementally

M7 should not be implemented as one large change to the screening workflow.

The safer integration sequence is:

```text
1. Inspect existing contracts
        ↓
2. Establish regression tests
        ↓
3. Introduce new AI domain structures
        ↓
4. Extend AI parsing/output
        ↓
5. Add metadata and safety validation
        ↓
6. Integrate with screening service
        ↓
7. Update API schemas
        ↓
8. Update API consumers
        ↓
9. Add frontend representation
        ↓
10. Run complete regression suite

```

Each step should leave the system in a verifiable state.

### Why This Matters

The existing Anveksha system already contains multiple working layers.

Large cross-layer changes make it difficult to determine whether a failure is
caused by:

* domain incompatibility


* service contract changes


* API schema changes


* AI parsing


* provider behaviour


* test assumptions


* frontend expectations



Incremental integration keeps the failure surface understandable.

---

## 6. Existing Tests Should Be Used Before and After Integration

Before modifying an established boundary:

```text
Run existing test suite
        ↓
Record baseline
        ↓
Make one logical change
        ↓
Run affected tests
        ↓
Run complete suite

```

For M7, the established M6 baseline is:

* 901 tests


* 901 passed


* 0 failures


* 0 errors



The final M7 report should record the final regression result after all M7
changes are complete.

### Principle

> Every major architectural integration should have a known pre-change
> baseline and a verified post-change state.
> 
> 

---

## 7. Final Integration Principle

The M7 integration should follow one overarching rule:

Extend the existing system before replacing it.

The goal is not to make the existing architecture disappear in favour of a
new abstraction.

The goal is to introduce advanced AI capabilities while preserving the
working foundations established through M1–M6.

The desired evolution is:

```text
M1–M3
Stable Screening Foundation
        ↓
M4
AI Capability
        ↓
M5–M6
Dashboard + Reports
        ↓
M7
Integrated AI Health Insights
        ↓
M8
Auditability
        ↓
M9
Security
        ↓
M10
Deployable Internal Release

```

M7 therefore represents an evolution of the existing architecture, not a
replacement of it.