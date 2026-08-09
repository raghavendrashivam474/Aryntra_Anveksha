# M7 Technical Incidents

## Milestone

M7 — Advanced AI & Health Insights

## Purpose

This document records concrete technical incidents encountered during M7
implementation and integration.

Unlike the broader M7 Engineering Lessons document, this file focuses on
specific failures, their root causes, the corrective actions taken, and the
verification required to prevent recurrence.

These incidents are preserved as part of Anveksha's engineering history.

---

# Incident 1 — Recommendation Attribute Mismatch

## Status

Resolved

## Component

Screening Service / Recommendation Integration

## Symptom

The M7 integration attempted to access:

```python
recommendation.text

```

The service failed because the existing Recommendation domain object does not
expose a text attribute.

## Actual Domain Structure

The existing recommendation model contains:

```text
Recommendation
├── title
├── description
└── priority

```

The implementation therefore attempted to consume a field that did not exist.

## Root Cause

The integration was implemented using an assumed representation of a
recommendation instead of inspecting the existing domain model.

The conceptual assumption was:

```text
Recommendation
    ↓
text

```

The actual implementation was:

```text
Recommendation
    ├── title
    ├── description
    └── priority

```

## Resolution

The integration was corrected to use the existing recommendation structure.

No unnecessary modification was made to the existing Recommendation domain
model simply to satisfy the new integration code.

## Verification

The affected service tests were executed after the correction.

The final M7 verification should confirm that:

* recommendation title is preserved


* recommendation description is preserved


* recommendation priority is preserved


* existing recommendation behaviour remains unchanged



## Engineering Lesson

Inspect and consume existing domain models according to their actual
implementation contract rather than introducing assumptions based on
terminology or conceptual meaning.

---

# Incident 2 — Screening Service Contract Change

## Status

Resolved

## Component

`complete_screening()` / Screening Service

## Symptom

The existing `complete_screening()` service returned a dictionary containing:

```text
session
assessment
recommendations

```

During M7 integration, the implementation was changed to return a
CombinedScreeningResult.

Existing service tests subsequently failed because they expected the established
dictionary contract.

## Root Cause

A new domain representation was introduced directly at an existing service
boundary.

The change was technically valid as a new abstraction, but it also changed the
observable contract of an established service.

## Existing Contract

The service previously returned:

```json
{
    "session": "...",
    "assessment": "...",
    "recommendations": "..."
}

```

## New Contract Attempt

The integration changed the return value to:

CombinedScreeningResult

This affected existing consumers and tests.

## Resolution

The contract change was treated as an intentional architectural change rather
than hiding the failure through compatibility code.

The affected tests were updated to reflect the new intended contract where the
new contract was intentionally adopted.

## Verification

The final verification must confirm that:

* the service returns the intended M7 contract


* all service consumers use the new contract correctly


* no stale assumptions about the previous return structure remain


* the complete regression suite passes



## Engineering Lesson

Changing a service return type is a contract migration, not merely an internal
refactor.

---

# Incident 3 — API Response Contract Change

## Status

Resolved

## Component

Screening API Endpoint / API Tests

## Symptom

Existing API tests expected:

```text
result["session"]
result["assessment"]
result["recommendations"]

```

The M7 integration introduced a new response structure based on the combined
screening result.

The existing API tests therefore failed.

## Root Cause

The service contract change propagated into the API response without treating
the API response shape as an independently managed public contract.

## Existing API Contract

The endpoint exposed top-level structures including:

* session


* assessment


* recommendations



Recommendation objects also exposed fields such as:

* title


* description


* priority



## Resolution

The API contract was intentionally evolved as part of M7.

The affected API schemas and tests were updated to represent the intended new
contract.

The change was not treated as an accidental implementation detail.

## Verification

The final verification must confirm that:

* the endpoint returns the intended schema


* API schema definitions match actual responses


* API tests reflect the intended contract


* recommendation fields remain correct


* no stale response-shape assumptions remain



## Engineering Lesson

API response changes must be intentional, documented, tested, and propagated
to all known consumers.

---

# Incident 4 — PowerShell UTF-8 BOM in JSON Fixtures

## Status

Resolved

## Component

AI Evaluation Test Fixtures

## Symptom

JSON scenario files generated through PowerShell contained a UTF-8 BOM:

```text
\ufeff

```

When these files were passed directly to Python JSON parsing, parsing failed.

The failure appeared as JSON decoding errors even though the visible JSON
content itself was valid.

## Root Cause

PowerShell file-writing behaviour introduced a BOM into some generated UTF-8
files.

The test loader assumed that all JSON fixtures were BOM-free UTF-8.

## Investigation

Multiple file-writing approaches were attempted, including explicit
UTF-8-without-BOM writing.

Some fixtures were corrected successfully, while other fixtures continued to
contain BOMs.

This demonstrated that continuing to control fixture encoding entirely through
PowerShell file-generation commands was unnecessarily fragile.

## Resolution

The final solution was moved to the test-loading boundary.

The JSON fixture loader should read files using:

```python
open(path, encoding="utf-8-sig")

```

This allows the loader to accept both:

* standard UTF-8


* UTF-8 containing a BOM



The BOM is transparently removed before JSON parsing.

## Verification

The AI evaluation suite must be executed after the loader change.

The final report should confirm that all affected JSON scenarios load correctly
and that the complete test suite remains green.

## Engineering Lesson

Known encoding variability should be handled at the appropriate input
boundary rather than relying on every fixture-generation mechanism to produce
identical byte-level output.

---

# Incident 5 — Safety Regex Failed to Match Natural Language Variation

## Status

Resolved

## Component

AI Safety Validation

## Symptom

The safety pattern was intended to detect unsafe medication instructions.

The pattern failed to match:

```text
stop taking your medication

```

even though it should have been classified as an unsafe instruction.

## Root Cause

The regular expression expected a narrower sequence in which the medication term
followed taking directly.

The actual natural-language phrase contained an additional word:

```text
stop taking your medication
            ^^^^

```

The regex therefore did not match the intended unsafe instruction.

## Resolution

The safety pattern was corrected to account for the intended natural-language
variation.

The safety test suite was expanded to cover multiple realistic formulations.

## Required Test Coverage

The tests should cover cases such as:

* stop taking medication


* stop taking your medication


* stop taking prescribed medication



along with legitimate negative cases that should not trigger the rule.

## Verification

The safety test suite must confirm that:

* intended unsafe instructions are detected


* common wording variations are detected


* legitimate text is not unnecessarily rejected


* case and punctuation variations are handled where required



## Engineering Lesson

Safety rules must be tested against realistic language variations rather
than relying on one exact phrase representation.

---

# Incident 6 — Six AI Evaluation Failures Caused by Shared BOM Root Cause

## Status

Resolved

## Component

AI Evaluation Suite

## Symptom

Six AI evaluation tests failed simultaneously.

The failures initially appeared to involve multiple scenario files and therefore
looked like separate test problems.

## Investigation

The failures were traced back to a common cause:

```text
JSON fixture
    ↓
UTF-8 BOM
    ↓
Scenario loader
    ↓
JSON parsing failure

```

The individual failing tests were therefore symptoms of the same underlying
encoding problem.

## Root Cause

The scenario loader assumed BOM-free UTF-8 input.

Some PowerShell-generated fixtures contained a UTF-8 BOM.

## Resolution

The test loader was changed to use:

```python
encoding="utf-8-sig"

```

This allows both BOM-free UTF-8 and UTF-8-with-BOM fixtures to be consumed
correctly.

## Engineering Significance

This incident demonstrated the importance of grouping related failures by root
cause.

Six failing tests did not necessarily represent six separate defects.

The correct debugging approach was:

```text
Multiple failures
       ↓
Identify common behaviour
       ↓
Trace shared dependency
       ↓
Find common root cause
       ↓
Apply one boundary-level fix
       ↓
Re-run complete suite

```

## Verification

The final M7 verification must confirm:

* all AI evaluation scenarios load correctly


* the six previously failing tests pass


* no additional fixture parsing failures exist


* the complete regression suite passes



## Final Verification Record

The incidents documented here should be considered closed only after the final
M7 regression run confirms that the implemented fixes do not introduce
additional failures.

The final M7 implementation report should record:

* total tests executed


* total tests passed


* total tests failed


* any intentionally changed contracts


* final AI evaluation status


* final safety validation status



This document intentionally records the incidents and their resolutions;
final numerical verification belongs in the M7 implementation report after the
complete milestone has been finalized.