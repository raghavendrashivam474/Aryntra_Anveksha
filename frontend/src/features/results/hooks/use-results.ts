/**
 * use-results.ts
 *
 * React Query hook for the results page.
 * Two-layer: React Query cache first, then backend GET fallback.
 */
"use client";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { getScreeningResult } from "@/lib/api/results";
import type { CompleteScreeningResponse } from "@/types";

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
    queryFn: () => {
      if (!sessionId) throw new Error("No session ID provided");
      return getScreeningResult(sessionId);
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