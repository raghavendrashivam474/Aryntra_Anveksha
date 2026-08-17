/**
 * dashboard-shell.tsx
 *
 * Orchestrator for the M9.4 dashboard experience.
 *
 * Data flow:
 *   Backend API
 *     → React Query hooks (useDashboardSummary, useDashboardStatistics, useDashboardTrends)
 *     → dashboard-shell (here) — manages state, routes loading/error/empty
 *     → section components — render only data, never compute clinical values
 *
 * Each section fails independently so one bad API response
 * does not blank the entire dashboard.
 *
 * Refresh behaviour:
 *   refetchOnWindowFocus is disabled project-wide (providers.tsx).
 *   The user must explicitly press Refresh to update data.
 */
"use client";

import React, { useState, useCallback } from "react";
import { useQueryClient } from "@tanstack/react-query";
import {
  useDashboardSummary,
  useDashboardStatistics,
  useDashboardTrends,
} from "@/hooks";

import {
  DashboardHeader,
  SummaryStrip,
  SummaryStripSkeleton,
  SummaryStripError,
  ScreeningTrendChart,
  ScreeningTrendSkeleton,
  ScreeningTrendError,
  RiskDistribution,
  RiskDistributionSkeleton,
  RiskDistributionError,
  StatisticsPanel,
  StatisticsPanelSkeleton,
  StatisticsPanelError,
  DashboardEmptyState,
} from "./components";
import type { TrendDays } from "./components";

// ---------------------------------------------------------------------------
// Shell
// ---------------------------------------------------------------------------
export function DashboardShell() {
  const queryClient = useQueryClient();

  // Time range state — drives useDashboardTrends
  const [days, setDays] = useState<TrendDays>(30);

  // Track whether a manual refresh is in flight
  const [isRefreshing, setIsRefreshing] = useState(false);

  // ── Data hooks ────────────────────────────────────────────────────────────
  const summaryQuery    = useDashboardSummary();
  const statisticsQuery = useDashboardStatistics();
  const trendsQuery     = useDashboardTrends(days);

  // ── Manual refresh ────────────────────────────────────────────────────────
  const handleRefresh = useCallback(async () => {
    setIsRefreshing(true);
    await Promise.allSettled([
      queryClient.invalidateQueries({ queryKey: ["dashboard", "summary"] }),
      queryClient.invalidateQueries({ queryKey: ["dashboard", "statistics"] }),
      queryClient.invalidateQueries({ queryKey: ["dashboard", "trends", days] }),
    ]);
    setIsRefreshing(false);
  }, [queryClient, days]);

  // ── Empty state guard ─────────────────────────────────────────────────────
  // Only show empty state when summary loaded successfully with zero data
  const isSystemEmpty =
    summaryQuery.isSuccess &&
    summaryQuery.data.total_screenings === 0 &&
    summaryQuery.data.total_patients === 0;

  // ── Render ────────────────────────────────────────────────────────────────
  return (
    <div className="space-y-6">
      {/* Header — always rendered */}
      <DashboardHeader
        selectedDays={days}
        onDaysChange={(d) => setDays(d as TrendDays)}
        onRefresh={handleRefresh}
        isRefreshing={isRefreshing}
        generatedAt={summaryQuery.data?.generated_at ?? null}
      />

      {/* Empty system state */}
      {isSystemEmpty && <DashboardEmptyState />}

      {/* ── Section 1: Summary KPI strip ─────────────────────────────────── */}
      {!isSystemEmpty && (
        <>
          {summaryQuery.isLoading && <SummaryStripSkeleton />}
          {summaryQuery.isError && (
            <SummaryStripError onRetry={summaryQuery.refetch} />
          )}
          {summaryQuery.isSuccess && (
            <SummaryStrip summary={summaryQuery.data} />
          )}
        </>
      )}

      {/* ── Section 2: Screening trend (full width) ───────────────────────── */}
      {!isSystemEmpty && (
        <>
          {trendsQuery.isLoading && <ScreeningTrendSkeleton />}
          {trendsQuery.isError && (
            <ScreeningTrendError onRetry={trendsQuery.refetch} />
          )}
          {trendsQuery.isSuccess && (
            <ScreeningTrendChart trends={trendsQuery.data} days={days} />
          )}
        </>
      )}

      {/* ── Section 3: Risk distribution + Statistics side by side ───────── */}
      {!isSystemEmpty && (
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {/* Risk distribution */}
          <div>
            {statisticsQuery.isLoading && <RiskDistributionSkeleton />}
            {statisticsQuery.isError && (
              <RiskDistributionError onRetry={statisticsQuery.refetch} />
            )}
            {statisticsQuery.isSuccess && (
              <RiskDistribution statistics={statisticsQuery.data} />
            )}
          </div>

          {/* Statistics panel */}
          <div>
            {statisticsQuery.isLoading && <StatisticsPanelSkeleton />}
            {statisticsQuery.isError && (
              <StatisticsPanelError onRetry={statisticsQuery.refetch} />
            )}
            {statisticsQuery.isSuccess && (
              <StatisticsPanel statistics={statisticsQuery.data} />
            )}
          </div>
        </div>
      )}
    </div>
  );
}
