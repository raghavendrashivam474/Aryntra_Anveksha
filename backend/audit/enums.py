"""
backend/audit/enums.py

Controlled vocabularies for the audit and compliance layer.

Design rules:
    - All enums use (str, Enum) so values serialise naturally to strings.
    - No business logic lives here.
    - Every valid audit action, actor type, resource type, and outcome
      is declared here and imported by all other audit modules.
    - Extend this file when new workflows are introduced; never use
      raw strings for audit vocabulary elsewhere in the codebase.
"""

from __future__ import annotations

from enum import Enum


class AuditAction(str, Enum):
    """
    Controlled vocabulary of every auditable action in Anveksha.

    Patient lifecycle
    -----------------
    PATIENT_CREATED  : A new patient record was created.
    PATIENT_VIEWED   : A patient record was read.
    PATIENT_UPDATED  : A patient record was modified.
    PATIENT_DELETED  : A patient record was removed.

    Screening lifecycle
    -------------------
    SCREENING_CREATED   : A new screening session was opened.
    SCREENING_STARTED   : The first response was submitted.
    RESPONSE_SUBMITTED  : A single question response was recorded.
    SCREENING_COMPLETED : The session was closed and assessed.
    SCREENING_ABANDONED : The session was closed without completion.

    Assessment
    ----------
    ASSESSMENT_GENERATED     : Deterministic risk assessment produced.
    AI_ASSESSMENT_GENERATED  : AI analysis succeeded and was recorded.
    AI_ASSESSMENT_FAILED     : AI analysis failed; fallback was used.

    Recommendations
    ---------------
    RECOMMENDATIONS_GENERATED : Recommendation set was produced.

    Reports (M6)
    ------------
    REPORT_GENERATED : A report object was built.
    REPORT_EXPORTED  : A report was exported (JSON / CSV / PDF).

    Authentication (stub for M9)
    ----------------------------
    LOGIN_SUCCESS : Successful authentication.
    LOGIN_FAILED  : Failed authentication attempt.
    LOGOUT        : Session terminated.
    """

    # Patient
    PATIENT_CREATED = "PATIENT_CREATED"
    PATIENT_VIEWED  = "PATIENT_VIEWED"
    PATIENT_UPDATED = "PATIENT_UPDATED"
    PATIENT_DELETED = "PATIENT_DELETED"

    # Screening
    SCREENING_CREATED   = "SCREENING_CREATED"
    SCREENING_STARTED   = "SCREENING_STARTED"
    RESPONSE_SUBMITTED  = "RESPONSE_SUBMITTED"
    SCREENING_COMPLETED = "SCREENING_COMPLETED"
    SCREENING_ABANDONED = "SCREENING_ABANDONED"

    # Assessment
    ASSESSMENT_GENERATED    = "ASSESSMENT_GENERATED"
    AI_ASSESSMENT_GENERATED = "AI_ASSESSMENT_GENERATED"
    AI_ASSESSMENT_FAILED    = "AI_ASSESSMENT_FAILED"

    # Recommendations
    RECOMMENDATIONS_GENERATED = "RECOMMENDATIONS_GENERATED"

    # Reports
    REPORT_GENERATED = "REPORT_GENERATED"
    REPORT_EXPORTED  = "REPORT_EXPORTED"

    # Authentication stubs (M9 will expand these)
    LOGIN_SUCCESS = "LOGIN_SUCCESS"
    LOGIN_FAILED  = "LOGIN_FAILED"
    LOGOUT        = "LOGOUT"


class AuditActorType(str, Enum):
    """
    Categories of actor that can perform auditable actions.

    USER        : An authenticated human user (role detail comes from M9).
    SYSTEM      : An internal automated process (e.g. screening service).
    AI_PROVIDER : An external AI provider (e.g. OpenAI, Ollama).
    ADMIN       : An administrative actor (placeholder for M9 RBAC).
    CLINICIAN   : A clinical practitioner (placeholder for M9 RBAC).
    VIEWER      : A read-only consumer (placeholder for M9 RBAC).
    """

    USER        = "USER"
    SYSTEM      = "SYSTEM"
    AI_PROVIDER = "AI_PROVIDER"
    ADMIN       = "ADMIN"
    CLINICIAN   = "CLINICIAN"
    VIEWER      = "VIEWER"


class AuditResourceType(str, Enum):
    """
    Categories of resource that audit events can reference.

    PATIENT    : A patient record.
    SCREENING  : A screening session.
    ASSESSMENT : A risk assessment.
    REPORT     : A generated or exported report.
    SYSTEM     : A system-level resource (e.g. configuration).
    """

    PATIENT    = "PATIENT"
    SCREENING  = "SCREENING"
    ASSESSMENT = "ASSESSMENT"
    REPORT     = "REPORT"
    SYSTEM     = "SYSTEM"


class AuditOutcome(str, Enum):
    """
    Result of an auditable action.

    SUCCESS : The action completed as expected.
    FAILURE : The action did not complete as expected.
    PARTIAL : The action partially completed (e.g. AI failed, fallback used).
    """

    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    PARTIAL = "PARTIAL"
