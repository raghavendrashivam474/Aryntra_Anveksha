/**
 * use-results.ts
 *
 * Two-layer: React Query cache (from useCompleteScreening) first,
 * then backend GET as fallback.
 *
 * Normalizes both response shapes into a consistent CompleteScreeningResponse
 * so downstream components can rely on a single contract.
 */
"use client";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { getScreeningResult } from "@/lib/api/results";
import type {
  CompleteScreeningResponse,
  ScreeningSession,
  Recommendation,
} from "@/types";

export const resultQueryKeys = {
  result: (sessionId: string) => ["screening-result", sessionId] as const,
};

interface UseScreeningResultOptions {
  sessionId: string | null;
}

interface UseScreeningResultReturn {
  result: CompleteScreeningResponse | undefined;
  isLoading: boolean;
  isError: boolean;
  error: Error | null;
  refetch: () => void;
  isFromCache: boolean;
}

// ---------------------------------------------------------------------------
// Normaliser
//
// Cache hit (from useCompleteScreening) is already CompleteScreeningResponse.
// Backend GET response has:
//   session_id, patient_id, completed_at,
//   deterministic_assessment, recommendations (with text/source/priority num)
//   NO ai_assessment, NO insights, NO ai_enhanced
//
// This function produces a consistent shape either way.
// ---------------------------------------------------------------------------

function normalizeResult(raw: unknown, sessionId: string): CompleteScreeningResponse {
  const r = raw as Record<string, unknown>;

  // If it's already the full shape (cache hit), return as-is
  if (r.session && r.ai_assessment && r.insights) {
    return r as unknown as CompleteScreeningResponse;
  }

  // Backend GET shape — construct the missing pieces
  const flatSessionId = (r.session_id as string) ?? sessionId;
  const flatPatientId = (r.patient_id as string) ?? "";
  const flatCompletedAt = (r.completed_at as string) ?? null;
  const detAssessment = (r.deterministic_assessment as { risk_level: string; score: number })
    ?? { risk_level: "unknown", score: 0 };

  const session: ScreeningSession = {
    id: flatSessionId,
    patient_id: flatPatientId,
    started_at: flatCompletedAt ?? new Date().toISOString(),
    completed_at: flatCompletedAt,
    status: "completed",
    overall_score: detAssessment.score,
    risk_level: detAssessment.risk_level as "low" | "medium" | "high",
  };

  // Normalise recommendations
  // Backend returns: { text, source, priority: number }
  // Frontend Recommendation type: { id, assessment_id, title, description, priority: string }
  const rawRecs = (r.recommendations as Array<Record<string, unknown>>) ?? [];
  const recommendations: Recommendation[] = rawRecs.map((rec, i) => {
    const priorityNum = rec.priority as number | string;
    const priorityStr =
      typeof priorityNum === "string"
        ? priorityNum
        : priorityNum === 1 ? "high" : priorityNum === 2 ? "medium" : "low";

    const text = (rec.text as string) ?? "";
    // Backend text has no separate title — use first sentence as title
    const firstPeriod = text.indexOf(".");
    const title = firstPeriod > 0 && firstPeriod < 80
      ? text.slice(0, firstPeriod + 1)
      : text.slice(0, 60) + (text.length > 60 ? "..." : "");
    const description = text;

    return {
      id: (rec.id as string) ?? `rec_${i}`,
      assessment_id: (rec.assessment_id as string) ?? "",
      title,
      description,
      priority: priorityStr as "high" | "medium" | "low",
    };
  });

  return {
    session,
    assessment: {
      id: "",
      session_id: flatSessionId,
      total_score: detAssessment.score,
      risk_level: detAssessment.risk_level as "low" | "medium" | "high",
      generated_at: flatCompletedAt ?? new Date().toISOString(),
    },
    recommendations,
    deterministic_assessment: detAssessment,
    ai_assessment: (r.ai_assessment as CompleteScreeningResponse["ai_assessment"]) ?? {
      available: false,
      ai_summary: "AI insights are available immediately after screening completion.",
      ai_confidence: 0,
      ai_reasoning: "",
      ai_observations: [],
      ai_provider: "none",
      ai_model: "none",
      prompt_version: "none",
      generated_at: null,
    },
    insights: (r.insights as CompleteScreeningResponse["insights"]) ?? {
      summary: "Complete the screening to view AI health insights.",
      key_findings: [],
      risk_factors: [],
      protective_factors: [],
      lifestyle_insights: [],
      follow_up_suggestions: [],
    },
    ai_enhanced: (r.ai_enhanced as boolean) ?? false,
  };
}

export function useScreeningResult({
  sessionId,
}: UseScreeningResultOptions): UseScreeningResultReturn {
  const queryClient = useQueryClient();

  const cached = sessionId
    ? queryClient.getQueryData<CompleteScreeningResponse>(
        resultQueryKeys.result(sessionId)
      )
    : undefined;

  const query = useQuery<CompleteScreeningResponse, Error>({
    queryKey: resultQueryKeys.result(sessionId ?? ""),
    queryFn: async () => {
      if (!sessionId) throw new Error("No session ID provided");
      const raw = await getScreeningResult(sessionId);
      return normalizeResult(raw, sessionId);
    },
    enabled: Boolean(sessionId),
    staleTime: cached ? Infinity : 5 * 60 * 1000,
    retry: 2,
    retryDelay: (attempt) => Math.min(1000 * 2 ** attempt, 10_000),
    initialData: cached,
    initialDataUpdatedAt: cached ? Date.now() : undefined,
  });

  return {
    result: query.data,
    isLoading: query.isLoading && !cached,
    isError: query.isError,
    error: query.error,
    refetch: query.refetch,
    isFromCache: Boolean(cached),
  };
}