/**
 * use-questions.ts
 * React Query hook for GET /questions
 */
"use client";
import { useQuery } from "@tanstack/react-query";
import { getQuestions } from "@/lib/api";

export function useQuestions() {
  return useQuery({
    queryKey:  ["questions"],
    queryFn:   getQuestions,
    staleTime: 5 * 60_000, // Questions rarely change - cache 5 minutes
  });
}
