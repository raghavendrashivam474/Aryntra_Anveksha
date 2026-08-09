# M7 Engineering Lessons

## Milestone

M7 — Advanced AI & Health Insights

## Purpose

This document preserves engineering lessons discovered while extending the
existing Aryntra Anveksha architecture during M7.

These lessons are intended to remain useful for future contributors and should be
considered when modifying existing domain, service, API, AI, or testing boundaries.

---

## 1. Verify Domain Contracts Before Integration

### Problem

During M7 integration, implementation logic initially assumed that a
`Recommendation` object exposed a `text` attribute.

The existing domain model does not define `Recommendation.text`.

The actual recommendation structure contains:

* `title`

* `description`

* `priority`


### Root Cause

The integration was designed from the conceptual meaning of a recommendation
rather than from the actual domain implementation.

### Lesson

Before integrating with an existing domain object:

1. Inspect the actual model.


2. Inspect its constructors and properties.


3. Inspect existing tests.


4. Inspect existing consumers.


5. Only then design the integration.



Do not infer domain attributes from terminology alone.

### Principle

> Existing domain models are contracts. Integration code must conform to the
> actual domain contract rather than an assumed representation.
> 
> 

---

## 2. Treat Existing Service Return Types as Contracts

### Problem

`complete_screening()` originally returned a dictionary containing:

* `session`

* `assessment`

* `recommendations`


During M7 integration, the implementation was changed to return a
`CombinedScreeningResult`.

This caused existing service tests to fail because they were written against the
established service contract.

### Root Cause

The new domain abstraction was introduced at a service boundary without first
determining the impact on existing consumers.

### Lesson

Before changing the return type of an established service:

1. Identify every consumer.


2. Identify existing tests.


3. Identify API dependencies.


4. Determine whether the contract is intentionally changing.


5. If it is changing, update the contract and all consumers together.


6. If it is not changing, introduce the new abstraction behind the existing
boundary.



### Principle

> A service return type is an architectural contract, not merely an implementation
> detail.
> 
> 

---

## 3. Treat API Response Shapes as Public Contracts

### Problem

Existing API tests expected the screening response to contain top-level fields
such as:

```text
result["session"]
result["assessment"]
result["recommendations"]

```

The M7 integration changed the response shape to use the new combined result
structure.

This caused API tests to fail.

### Root Cause

The implementation treated the response-shape change as an internal refactor,
although it changed the externally observable API contract.

### Lesson

Any API response-shape change must be treated as an intentional contract change.

Before changing it:

1. Inspect existing API schemas.


2. Inspect API tests.


3. Identify frontend and API consumers.


4. Decide whether compatibility is required.


5. Update schemas, tests, clients, and documentation together.



### Principle

> API response structures are public boundaries. Changing them requires explicit
> contract evolution.
> 
> 

---

## 4. Treat Tests as Evidence of Existing Contracts

### Problem

When existing tests failed after the M7 integration, it was initially tempting
to treat them simply as outdated tests.

However, the failures revealed actual assumptions made by the existing system.

The tests documented:

* service return structure


* API response structure


* recommendation fields


* existing behaviour



### Lesson

Tests are not merely checks for implementation correctness.

They are also evidence of what the existing system currently promises.

The correct workflow is:

```text
Existing implementation
        ↓
Existing tests
        ↓
Identify current contract
        ↓
Decide whether contract should change
        ↓
Change implementation + tests together
        ↓
Run regression suite

```

If the contract intentionally changes, updating the tests is correct.

However, tests should not be changed merely to make a failing implementation pass.

### Principle

> A failing test should trigger contract investigation before test modification.
> 
> 

---

## 5. Verify Encoding When Generating Machine-Readable Files

### Problem

JSON test fixtures generated through PowerShell caused JSON parsing failures
because UTF-8 BOM characters (`\ufeff`) were introduced into fixture files.

Python's standard JSON parser can reject a BOM when it is passed directly into
`json.loads()`.

### Root Cause

The file-generation process and the file-reading process did not have a
consistently controlled encoding contract.

PowerShell UTF-8 behaviour can differ depending on the command and environment,
so generated files cannot always be assumed to be BOM-free.

### Lesson

When generating machine-readable files:

1. Know which encoding the consumer expects.


2. Inspect the actual file encoding when parsing fails unexpectedly.


3. Do not assume that a command labelled `UTF8` necessarily produces the exact
byte representation expected by every consumer.


4. Prefer handling encoding deliberately at the appropriate boundary.



### Principle

> Encoding is part of a machine-readable file's contract and should be treated
> explicitly rather than assumed.
> 
> 

---

## 6. Test Safety Patterns Against Realistic Language Variations

### Problem

A safety regular expression intended to detect unsafe medication instructions did
not match:

```text
stop taking your medication

```

The original expression handled a narrower wording pattern and failed when the
word your appeared between taking and medication.

### Root Cause

The safety pattern was designed around an expected phrase structure rather than
realistic variations in natural language.

### Lesson

Safety-related pattern matching must be tested against:

* exact phrases


* common wording variations


* inserted words


* different capitalization


* punctuation


* plural/singular variations where applicable


* legitimate negative cases



For example, a safety test suite should distinguish between:

* stop taking medication


* stop taking your medication


* stop taking prescribed medication



and legitimate text that should not be rejected.

### Additional Principle

Regex-based safety checks should be treated as one defensive layer rather than
as proof that an AI response is safe.

### Principle

> Safety controls must be evaluated against realistic language, not only the
> exact phrase used when the rule was written.
> 
> 

---

## 7. Handle BOM Variability at the Test-Loader Boundary

### Problem

Six AI evaluation tests failed because JSON scenario fixtures contained a UTF-8
BOM.

Multiple fixture-writing approaches were attempted, including explicit
UTF-8-without-BOM writing.

Most files were corrected, but BOM-related failures remained in some fixtures,
demonstrating that continuing to control the byte-level encoding of every
PowerShell-generated fixture was unnecessarily fragile.

### Root Cause

The test loader assumed that every JSON fixture would be BOM-free.

The fixture-generation environment could still produce BOM-containing files.

### Resolution

The test loader should read scenario fixtures using:

```python
open(path, encoding="utf-8-sig")

```

utf-8-sig accepts normal UTF-8 and transparently removes a UTF-8 BOM when one
is present.

The resulting boundary becomes:

```text
JSON Fixture
     ↓
Scenario Loader
     ↓
UTF-8 / UTF-8-BOM handling
     ↓
BOM removed when present
     ↓
json.loads()
     ↓
Scenario Object

```

### Lesson

For test fixtures, encoding tolerance at the reading boundary is more robust
than requiring every fixture-generation mechanism to produce identical byte-level
encoding.

### Principle

> Handle known encoding variability at the appropriate input boundary instead
> of making every fixture-generation process responsible for eliminating it.
> 
> 

---

## Summary

The M7 integration work reinforced several broader engineering principles:

* Verify existing domain contracts before integrating new capabilities.


* Treat established service return types as contracts.


* Treat API response structures as public contracts.


* Use tests as evidence of existing system behaviour.


* Treat encoding as an explicit machine-readable data concern.


* Test safety mechanisms against realistic language variations.


* Handle known fixture encoding variability at the input boundary.



These lessons should be considered during future milestones, particularly when
introducing changes to the screening workflow, AI pipeline, API contracts, or
automated evaluation infrastructure.