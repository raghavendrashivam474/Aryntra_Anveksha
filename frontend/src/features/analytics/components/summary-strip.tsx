/**
 * summary-strip.tsx
 *
 * Five KPI cards across the top of the dashboard.
 * Reads from DashboardSummary — never calculates values.
 *
 * Backend fields consumed:
 *   total_patients, total_screenings, high_risk_pct,
 *   ai_usage_pct, completion_rate, average_score
 */
"use client";

import React from "react";
import {
  Users,
  ClipboardList,
  AlertTriangle,
  Brain,
  CheckCircle2,
} from "lucide-react";
import { StatCard } from "@/components/ui";
import { Skeleton } from "@/components/feedback/loading";
import { ErrorState } from "@/components/feedback";
import { Button } from "@/components/ui";
import type { DashboardSummary } from "@/types";

// ---------------------------------------------------------------------------
// Loading skeleton — five card-shaped pulses
// ---------------------------------------------------------------------------
export function SummaryStripSkeleton() {
  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
      {Array.from({ length: 5 }).map((_, i) => (
        <Skeleton key={i} className="h-28 rounded-xl" />
      ))}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Error state
// ---------------------------------------------------------------------------
interface SummaryStripErrorProps {
  onRetry: () => void;
}
export function SummaryStripError({ onRetry }: SummaryStripErrorProps) {
  return (
    <ErrorState
      title="Could not load summary"
      description="Dashboard KPIs are unavailable right now."
      action={
        <Button variant="outline" size="sm" onClick={onRetry}>
          Retry
        </Button>
      }
    />
  );
}

// ---------------------------------------------------------------------------
// Populated strip
// ---------------------------------------------------------------------------
interface SummaryStripProps {
  summary: DashboardSummary;
}

export function SummaryStrip({ summary }: SummaryStripProps) {
  const highRiskPct = summary.high_risk_pct ?? 0;
  const aiUsagePct  = summary.ai_usage_pct  ?? 0;
  const completionRate = summary.completion_rate ?? 0;

  // Determine variant for high-risk card based on percentage
  // This is a DISPLAY decision only — the risk value itself came from backend
  const riskVariant: "danger" | "warning" | "success" =
    highRiskPct >= 0.3 ? "danger" :
    highRiskPct >= 0.15 ? "warning" :
    "success";

  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
      <StatCard
        label="Total Patients"
        value={summary.total_patients.toLocaleString("en-IN")}
        description="Registered in system"
        icon={<Users className="h-5 w-5" />}
        variant="info"
      />

      <StatCard
        label="Total Screenings"
        value={summary.total_screenings.toLocaleString("en-IN")}
        description="All-time sessions"
        icon={<ClipboardList className="h-5 w-5" />}
        variant="default"
      />

      <StatCard
        label="High Risk"
        value={`${(highRiskPct * 100).toFixed(1)}%`}
        description="Of completed screenings"
        icon={<AlertTriangle className="h-5 w-5" />}
        variant={riskVariant}
      />

      <StatCard
        label="AI Enhanced"
        value={`${(aiUsagePct * 100).toFixed(1)}%`}
        description="Screenings with AI insights"
        icon={<Brain className="h-5 w-5" />}
        variant="default"
      />

      <StatCard
        label="Completion Rate"
        value={`${(completionRate * 100).toFixed(1)}%`}
        description="Sessions completed"
        icon={<CheckCircle2 className="h-5 w-5" />}
        variant={completionRate >= 0.8 ? "success" : "warning"}
      />
    </div>
  );
}
