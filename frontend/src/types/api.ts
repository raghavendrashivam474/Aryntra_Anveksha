/**
 * api.ts
 *
 * TypeScript interfaces that mirror every Pydantic schema returned
 * by the Anveksha backend API.
 *
 * Source of truth: backend/schemas/*.py and backend/audit/schemas.py
 *
 * Rules:
 *   - Do NOT add business logic here
 *   - Do NOT add computed fields here
 *   - These are pure data contracts
 *   - All field names must exactly match the backend JSON keys
 */

import type {
  Gender,
  SessionStatus,
  RiskLevel,
  QuestionCategory,
  AnswerType,
  RecommendationPriority,
  AuditAction,
  AuditActorType,
  AuditResourceType,
  AuditOutcome,
} from "./enums";

// ---------------------------------------------------------------------------
// Health
// GET /health
// ---------------------------------------------------------------------------
export interface HealthResponse {
  status: string;
  milestone: string;
  domain: string;
  api: string;
}

// ---------------------------------------------------------------------------
// Patient
// POST /patients         -> PatientSchema
// GET  /patients/{id}   -> PatientSchema
// ---------------------------------------------------------------------------
export interface PatientCreateRequest {
  full_name: string;
  age: number;
  gender: Gender;
  phone_number?: string | null;
  email?: string | null;
}

export interface Patient {
  id: string;
  full_name: string;
  age: number;
  gender: Gender;
  phone_number: string | null;
  email: string | null;
  created_at: string;   // ISO 8601
  updated_at: string;   // ISO 8601
}

// ---------------------------------------------------------------------------
// Screening Session
// POST /screenings              -> ScreeningSessionSchema
// GET  /screenings/{id}        -> ScreeningSessionSchema
// POST /screenings/{id}/complete -> CompleteScreeningResponse
// ---------------------------------------------------------------------------
export interface ScreeningCreateRequest {
  patient_id: string;
}

export interface ScreeningSession {
  id: string;
  patient_id: string;
  started_at: string;         // ISO 8601
  completed_at: string | null; // ISO 8601 or null
  status: SessionStatus;
  overall_score: number | null;
  risk_level: RiskLevel | null;
}

// ---------------------------------------------------------------------------
// Questions
// GET /questions -> list[ScreeningQuestionSchema]
// ---------------------------------------------------------------------------
export interface ScreeningQuestion {
  id: string;
  question: string;
  category: QuestionCategory;
  answer_type: AnswerType;
  weight: number;
  required: boolean;
  order: number;
  options: string[] | null;
}

// ---------------------------------------------------------------------------
// Patient Responses
// POST /responses -> PatientResponseSchema
// ---------------------------------------------------------------------------
export interface SubmitResponseRequest {
  session_id: string;
  question_id: string;
  answer: string;
}

export interface PatientResponse {
  id: string;
  session_id: string;
  question_id: string;
  answer: string;
  score: number | null;
}

// ---------------------------------------------------------------------------
// Risk Assessment
// Returned inside CompleteScreeningResponse
// ---------------------------------------------------------------------------
export interface RiskAssessment {
  id: string;
  session_id: string;
  total_score: number;
  risk_level: RiskLevel;
  generated_at: string; // ISO 8601
}

// ---------------------------------------------------------------------------
// Recommendations
// Returned inside CompleteScreeningResponse
// ---------------------------------------------------------------------------
export interface Recommendation {
  id: string;
  assessment_id: string;
  title: string;
  description: string;
  priority: RecommendationPriority;
}

// ---------------------------------------------------------------------------
// AI Assessment (M7)
// Returned inside CompleteScreeningResponse
// ---------------------------------------------------------------------------
export interface AIAssessment {
  available: boolean;
  ai_summary: string;
  ai_confidence: number;   // 0.0 - 1.0
  ai_reasoning: string;
  ai_observations: string[];
  ai_provider: string;
  ai_model: string;
  prompt_version: string;
  generated_at: string | null; // ISO 8601 or null
}

export interface AIHealthInsights {
  summary: string;
  key_findings: string[];
  risk_factors: string[];
  protective_factors: string[];
  lifestyle_insights: string[];
  follow_up_suggestions: string[];
}

export interface DeterministicAssessment {
  risk_level: string;
  score: number;
}

export interface EnhancedRecommendation {
  text: string;
  source: "ai" | "deterministic";
  priority: number;
}

// POST /screenings/{id}/complete
export interface CompleteScreeningResponse {
  // Legacy fields (backward compat)
  session: ScreeningSession;
  assessment: RiskAssessment;
  recommendations: Recommendation[];

  // M7 structured fields
  deterministic_assessment: DeterministicAssessment;
  ai_assessment: AIAssessment;
  insights: AIHealthInsights;
  ai_enhanced: boolean;
}

// ---------------------------------------------------------------------------
// Dashboard Analytics
// GET /dashboard/summary
// GET /dashboard/statistics
// GET /dashboard/charts
// GET /dashboard/trends
// GET /dashboard/export
// ---------------------------------------------------------------------------
export interface DashboardSummary {
  total_patients: number;
  total_screenings: number;
  average_risk: number;
  high_risk_pct: number;
  ai_usage_pct: number;
  average_score: number;
  completion_rate: number;
  generated_at: string;
}

export interface DistributionEntry {
  label: string;
  count: number;
  pct: number;
}

export interface DashboardStatistics {
  risk_distribution: DistributionEntry[];
  gender_distribution: DistributionEntry[];
  age_distribution: DistributionEntry[];
  category_distribution: DistributionEntry[];
  recommendation_frequency: DistributionEntry[];
}

export interface DailyPoint {
  date: string;
  value: number;
}

export interface DashboardTrends {
  screenings_per_day: DailyPoint[];
  new_patients_per_day: DailyPoint[];
  average_score_trend: DailyPoint[];
  risk_trend: DailyPoint[];
  ai_usage_trend: DailyPoint[];
}

export interface PieChartData {
  labels: string[];
  values: number[];
}

export interface BarChartData {
  categories: string[];
  values: number[];
}

export interface LineSeriesData {
  name: string;
  values: number[];
}

export interface LineChartData {
  dates: string[];
  series: LineSeriesData[];
}

export interface DashboardCharts {
  risk_distribution: PieChartData | null;
  gender_distribution: PieChartData | null;
  age_distribution: BarChartData | null;
  daily_screenings: LineChartData | null;
  average_score_trend: LineChartData | null;
  recommendation_frequency: BarChartData | null;
  ai_usage_trend: LineChartData | null;
}

// ---------------------------------------------------------------------------
// Audit
// GET /audit/events
// GET /audit/events/{id}
// GET /audit/resources/{type}/{id}
// ---------------------------------------------------------------------------
export interface AuditEvent {
  id: string;
  timestamp: string;        // ISO 8601
  action: AuditAction;
  actor_type: AuditActorType;
  actor_id: string;
  resource_type: AuditResourceType;
  resource_id: string;
  outcome: AuditOutcome;
  correlation_id: string | null;
  metadata: Record<string, unknown>;
  source: string;
}

export interface AuditEventList {
  total: number;
  events: AuditEvent[];
}

// ---------------------------------------------------------------------------
// Shared API error shape
// FastAPI returns: { detail: string }
// ---------------------------------------------------------------------------
export interface ApiError {
  detail: string;
}
