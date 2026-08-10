/**
 * results.ts
 *
 * API function for retrieving a completed screening result.
 * Read-only - does not trigger scoring or AI inference.
 */
import { apiClient } from "./client";
import type { CompleteScreeningResponse } from "@/types";

/**
 * Fetch the persisted result for a completed screening session.
 * Maps to: GET /screenings/{session_id}/results
 */
export async function getScreeningResult(
  sessionId: string
): Promise<CompleteScreeningResponse> {
  const { data } = await apiClient.get<CompleteScreeningResponse>(
    `/screenings/${sessionId}/results`
  );
  return data;
}