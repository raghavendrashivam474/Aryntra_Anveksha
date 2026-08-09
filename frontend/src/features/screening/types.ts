/**
 * screening/types.ts
 * Internal types for the M9.2 screening workflow.
 * These are frontend-only state types, not backend contracts.
 */

import type { ScreeningQuestion } from "@/types";

// --- Workflow Steps -----------------------------------------------------------

export type ScreeningStep =
  | "patient-entry"
  | "introduction"
  | "questionnaire"
  | "review"
  | "processing"
  | "complete";

// --- Local Answer State -------------------------------------------------------

/**
 * Tracks what the user has entered locally.
 * persisted = backend has accepted it.
 * error     = last submit attempt failed.
 */
export interface LocalAnswer {
  questionId: string;
  value: string;
  persisted: boolean;
  error: string | null;
}

// Map from questionId -> LocalAnswer
export type AnswerMap = Record<string, LocalAnswer>;

// --- Questionnaire Navigation -------------------------------------------------

export interface QuestionnaireState {
  questions: ScreeningQuestion[];
  currentIndex: number;
  answers: AnswerMap;
}

// --- Validation ---------------------------------------------------------------

export interface FieldError {
  field: string;
  message: string;
}
