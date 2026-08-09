/**
 * enums.ts
 *
 * Mirrors backend/domain/enums.py and backend/audit/enums.py.
 * These are the ONLY valid values for each field.
 * Do not add values here — they must match the backend exactly.
 */

// backend/domain/enums.py :: Gender
export type Gender =
  | "male"
  | "female"
  | "other"
  | "prefer_not_to_say";

// backend/domain/enums.py :: SessionStatus
export type SessionStatus =
  | "in_progress"
  | "completed"
  | "abandoned";

// backend/domain/enums.py :: RiskLevel
export type RiskLevel =
  | "low"
  | "medium"
  | "high";

// backend/domain/enums.py :: QuestionCategory
export type QuestionCategory =
  | "lifestyle"
  | "diabetes"
  | "cardiovascular"
  | "respiratory"
  | "general";

// backend/domain/enums.py :: AnswerType
export type AnswerType =
  | "yes_no"
  | "scale"
  | "text"
  | "numeric"
  | "choice";

// backend/domain/enums.py :: RecommendationPriority
export type RecommendationPriority =
  | "high"
  | "medium"
  | "low";

// backend/audit/enums.py :: AuditAction
export type AuditAction =
  | "PATIENT_CREATED"
  | "PATIENT_VIEWED"
  | "PATIENT_UPDATED"
  | "PATIENT_DELETED"
  | "SCREENING_CREATED"
  | "SCREENING_STARTED"
  | "RESPONSE_SUBMITTED"
  | "SCREENING_COMPLETED"
  | "SCREENING_ABANDONED"
  | "ASSESSMENT_GENERATED"
  | "AI_ASSESSMENT_GENERATED"
  | "AI_ASSESSMENT_FAILED"
  | "RECOMMENDATIONS_GENERATED"
  | "REPORT_GENERATED"
  | "REPORT_EXPORTED"
  | "LOGIN_SUCCESS"
  | "LOGIN_FAILED"
  | "LOGOUT";

// backend/audit/enums.py :: AuditActorType
export type AuditActorType =
  | "USER"
  | "SYSTEM"
  | "AI_PROVIDER"
  | "ADMIN"
  | "CLINICIAN"
  | "VIEWER";

// backend/audit/enums.py :: AuditResourceType
export type AuditResourceType =
  | "PATIENT"
  | "SCREENING"
  | "ASSESSMENT"
  | "REPORT"
  | "SYSTEM";

// backend/audit/enums.py :: AuditOutcome
export type AuditOutcome =
  | "SUCCESS"
  | "FAILURE"
  | "PARTIAL";
