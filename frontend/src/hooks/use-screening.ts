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
      // Invalidate screening so it re-fetches with completed status
      queryClient.invalidateQueries({ queryKey: ["screening", result.session.id] });
    },
  });
}

export function useSubmitResponse() {
  return useMutation({
    mutationFn: (payload: SubmitResponseRequest) => submitResponse(payload),
  });
}
