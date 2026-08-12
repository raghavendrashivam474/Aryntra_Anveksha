/**
 * dashboard-header.tsx
 *
 * Dashboard page header with:
 *   - Title and description
 *   - Time-range selector (7 / 30 / 90 days) — drives useDashboardTrends(days)
 *   - Explicit refresh button
 *
 * No clinical logic here. This is pure presentation + user controls.
 */
"use client";

import React from "react";
import { RefreshCw, BarChart3 } from "lucide-react";
import { Button } from "@/components/ui";
import { cn } from "@/lib/utils";

export const TREND_DAYS_OPTIONS = [7, 30, 90] as const;
export type TrendDays = (typeof TREND_DAYS_OPTIONS)[number];

interface DashboardHeaderProps {
  selectedDays: TrendDays;
  onDaysChange: (days: TrendDays) => void;
  onRefresh: () => void;
  isRefreshing?: boolean;
  generatedAt?: string | null;
}

export function DashboardHeader({
  selectedDays,
  onDaysChange,
  onRefresh,
  isRefreshing = false,
  generatedAt,
}: DashboardHeaderProps) {
  return (
    <div className="mb-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        {/* Left: title block */}
        <div className="flex items-start gap-3">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10">
            <BarChart3 className="h-5 w-5 text-primary" aria-hidden="true" />
          </div>
          <div>
            <h1 className="text-h2 font-bold text-foreground">Dashboard</h1>
            <p className="text-body-sm text-muted-foreground mt-0.5">
              Population analytics and system overview
              {generatedAt && (
                <span className="ml-2 text-caption text-muted-foreground/70">
                  · Updated {new Intl.DateTimeFormat("en-IN", {
                    hour: "2-digit",
                    minute: "2-digit",
                    hour12: false,
                  }).format(new Date(generatedAt))}
                </span>
              )}
            </p>
          </div>
        </div>

        {/* Right: controls */}
        <div className="flex items-center gap-2 shrink-0">
          {/* Time range selector */}
          <div
            className="flex rounded-lg border border-border bg-muted p-0.5"
            role="group"
            aria-label="Select time range"
          >
            {TREND_DAYS_OPTIONS.map((days) => (
              <button
                key={days}
                onClick={() => onDaysChange(days)}
                aria-pressed={selectedDays === days}
                className={cn(
                  "rounded-md px-3 py-1.5 text-caption font-medium transition-colors duration-150",
                  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                  selectedDays === days
                    ? "bg-surface text-foreground shadow-xs"
                    : "text-muted-foreground hover:text-foreground"
                )}
              >
                {days}d
              </button>
            ))}
          </div>

          {/* Refresh button */}
          <Button
            variant="outline"
            size="sm"
            onClick={onRefresh}
            loading={isRefreshing}
            aria-label="Refresh dashboard data"
          >
            <RefreshCw className="h-4 w-4" aria-hidden="true" />
            <span className="hidden sm:inline">Refresh</span>
          </Button>
        </div>
      </div>

      {/* Divider */}
      <div className="mt-4 h-px w-full bg-border" />
    </div>
  );
}
