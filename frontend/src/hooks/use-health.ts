/**
 * use-health.ts
 * React Query hook for GET /health
 */
"use client";
import { useQuery } from "@tanstack/react-query";
import { checkHealth } from "@/lib/api";

export function useHealth() {
  return useQuery({
    queryKey:  ["health"],
    queryFn:   checkHealth,
    staleTime: 30_000,
    retry:     1,
  });
}
