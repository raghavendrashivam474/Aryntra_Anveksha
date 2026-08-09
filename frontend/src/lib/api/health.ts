/**
 * health.ts
 * GET /health
 */
import { apiClient } from "./client";
import type { HealthResponse } from "@/types";

export async function checkHealth(): Promise<HealthResponse> {
  const { data } = await apiClient.get<HealthResponse>("/health");
  return data;
}
