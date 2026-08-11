/**
 * use-screening.ts
 * React Query hooks for screening session operations.
 */
"use client";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  getScreening,
  createScreening,
  completeScreening,
  submitResponse,
} from "@/lib/api";
import type { ScreeningCreateRequest, SubmitResponseRequest } from "@/types";

export function useScreening(sessionId: string | null) {
  return useQuery({
    queryKey: ["screening", sessionId],
    queryFn:  () => getScreening(sessionId!),
    enabled:  !!sessionId,
  });
}

export function useCreateScreening() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (payload: ScreeningCreateRequest) => createScreening(payload),
    onSuccess: (session) => {
      queryClient.setQueryData(["screening", session.id], session);
    },
  });
}

export function useCompleteScreening() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (sessionId: string) => completeScreening(sessionId),
    onSuccess: (result) => {
      // Invalidate session so it re-fetches with completed status
      queryClient.invalidateQueries({
        queryKey: ["screening", result.session.id],
      });

      // Cache the full completion result including AI data.
      // The results page reads this cache first via useScreeningResult.
      // If the user refreshes or navigates directly to /results?session=id,
      // the cache will be empty and the results page falls back to the
      // GET /screenings/{id}/results endpoint (deterministic data only).
      queryClient.setQueryData(
        ["screening-result", result.session.id],
        result
      );
    },
  });
}

export function useSubmitResponse() {
  return useMutation({
    mutationFn: (payload: SubmitResponseRequest) => submitResponse(payload),
  });
}
