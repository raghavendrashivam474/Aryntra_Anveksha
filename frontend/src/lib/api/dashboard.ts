/**
 * dashboard.ts
 *
 * API functions for Dashboard Analytics.
 *
 * Endpoints:
 *   GET /dashboard/summary    -> high-level KPI numbers
 *   GET /dashboard/statistics -> distribution breakdowns
 *   GET /dashboard/charts     -> chart-ready data structures
 *   GET /dashboard/trends     -> time-series trend data
 *   GET /dashboard/export     -> full export payload
 */
import { apiClient } from "./client";
import type {
  DashboardSummary,
  DashboardStatistics,
  DashboardCharts,
  DashboardTrends,
} from "@/types";

export async function getDashboardSummary(): Promise<DashboardSummary> {
  const { data } = await apiClient.get<DashboardSummary>("/dashboard/summary");
  return data;
}

export async function getDashboardStatistics(): Promise<DashboardStatistics> {
  const { data } = await apiClient.get<DashboardStatistics>("/dashboard/statistics");
  return data;
}

export async function getDashboardCharts(): Promise<DashboardCharts> {
  const { data } = await apiClient.get<DashboardCharts>("/dashboard/charts");
  return data;
}

export async function getDashboardTrends(days: number = 30): Promise<DashboardTrends> {
  const { data } = await apiClient.get<DashboardTrends>("/dashboard/trends", {
    params: { days },
  });
  return data;
}

export async function getDashboardExport(): Promise<unknown> {
  const { data } = await apiClient.get("/dashboard/export");
  return data;
}
