/**
 * use-dashboard.ts
 * React Query hooks for dashboard analytics.
 */
"use client";
import { useQuery } from "@tanstack/react-query";
import {
  getDashboardSummary,
  getDashboardStatistics,
  getDashboardCharts,
  getDashboardTrends,
} from "@/lib/api";

export function useDashboardSummary() {
  return useQuery({
    queryKey: ["dashboard", "summary"],
    queryFn:  getDashboardSummary,
    staleTime: 60_000, // Dashboard refreshes every minute
  });
}

export function useDashboardStatistics() {
  return useQuery({
    queryKey: ["dashboard", "statistics"],
    queryFn:  getDashboardStatistics,
    staleTime: 60_000,
  });
}

export function useDashboardCharts() {
  return useQuery({
    queryKey: ["dashboard", "charts"],
    queryFn:  getDashboardCharts,
    staleTime: 60_000,
  });
}

export function useDashboardTrends(days: number = 30) {
  return useQuery({
    queryKey: ["dashboard", "trends", days],
    queryFn:  () => getDashboardTrends(days),
    staleTime: 60_000,
  });
}
