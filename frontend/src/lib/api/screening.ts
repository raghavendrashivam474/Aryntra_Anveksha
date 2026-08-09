/**
 * screening.ts
 *
 * API functions for the Screening workflow.
 *
 * Endpoints:
 *   POST /screenings               -> start a new screening session
 *   GET  /screenings/{id}         -> retrieve session state
 *   POST /screenings/{id}/complete -> complete session + get assessment
 *   GET  /questions               -> retrieve all screening questions
 *   POST /responses               -> submit a patient response
 */
import { apiClient } from "./client";
import type {
  ScreeningSession,
  ScreeningCreateRequest,
  ScreeningQuestion,
  SubmitResponseRequest,
  PatientResponse,
  CompleteScreeningResponse,
} from "@/types";

/**
 * Start a new screening session for a patient.
 * Maps to: POST /screenings
 */
export async function createScreening(
  payload: ScreeningCreateRequest
): Promise<ScreeningSession> {
  const { data } = await apiClient.post<ScreeningSession>("/screenings", payload);
  return data;
}

/**
 * Retrieve a screening session by ID.
 * Maps to: GET /screenings/{session_id}
 */
export async function getScreening(sessionId: string): Promise<ScreeningSession> {
  const { data } = await apiClient.get<ScreeningSession>(`/screenings/${sessionId}`);
  return data;
}

/**
 * Complete a screening session.
 * Triggers deterministic scoring + AI analysis.
 * AI failure never causes this to fail — check response.ai_enhanced.
 * Maps to: POST /screenings/{session_id}/complete
 */
export async function completeScreening(
  sessionId: string
): Promise<CompleteScreeningResponse> {
  const { data } = await apiClient.post<CompleteScreeningResponse>(
    `/screenings/${sessionId}/complete`
  );
  return data;
}

/**
 * Retrieve all screening questions.
 * Maps to: GET /questions
 */
export async function getQuestions(): Promise<ScreeningQuestion[]> {
  const { data } = await apiClient.get<ScreeningQuestion[]>("/questions");
  return data;
}

/**
 * Submit a patient response to a single question.
 * Maps to: POST /responses
 */
export async function submitResponse(
  payload: SubmitResponseRequest
): Promise<PatientResponse> {
  const { data } = await apiClient.post<PatientResponse>("/responses", payload);
  return data;
}
