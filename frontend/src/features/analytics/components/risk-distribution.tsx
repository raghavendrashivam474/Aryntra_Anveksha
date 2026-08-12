/**
 * risk-distribution.tsx
 *
 * Visualises the risk distribution from DashboardStatistics.
 * Uses a recharts BarChart.
 *
 * Frontend rule: we receive classification labels FROM the backend.
 * We do NOT apply thresholds here.
 */
"use client";

import React from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Cell,
  ResponsiveContainer,
} from "recharts";
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from "@/components/ui";
import { Skeleton } from "@/components/feedback/loading";
import { EmptyState } from "@/components/feedback";
import { ErrorState } from "@/components/feedback";
import { Button } from "@/components/ui";
import { PieChart as PieIcon } from "lucide-react";
import type { DashboardStatistics, DistributionEntry } from "@/types";

// ---------------------------------------------------------------------------
// Colour map — display only, no clinical meaning
// ---------------------------------------------------------------------------
const RISK_COLOURS: Record<string, string> = {
  low:    "hsl(142 71% 45%)",
  medium: "hsl(38 92% 50%)",
  high:   "hsl(0 84% 60%)",
};

function fallbackColour(label: string): string {
  return RISK_COLOURS[label.toLowerCase()] ?? "hsl(221 83% 53%)";
}

// ---------------------------------------------------------------------------
// Shared tooltip style
// ---------------------------------------------------------------------------
const TOOLTIP_STYLE = {
  backgroundColor: "hsl(0 0% 100%)",
  border: "1px solid hsl(220 13% 88%)",
  borderRadius: "0.5rem",
  fontSize: "0.8125rem",
};

// ---------------------------------------------------------------------------
// Tooltip formatter
// recharts passes (value, name, props) where props.payload is the data point.
// We define a local shape for the payload so we avoid `any`.
// ---------------------------------------------------------------------------
interface RiskChartPayload {
  pct?: string;
}
interface RiskTooltipProps {
  payload?: RiskChartPayload;
}

function riskTooltipFormatter(
  value: unknown,
  _name: unknown,
  props: RiskTooltipProps
): [string, string] {
  const count = Number(value ?? 0);
  const pct   = props?.payload?.pct ?? "";
  return [`${count} (${pct})`, "Patients"];
}

// ---------------------------------------------------------------------------
// Skeleton
// ---------------------------------------------------------------------------
export function RiskDistributionSkeleton() {
  return (
    <Card>
      <CardHeader>
        <Skeleton className="h-5 w-40" />
        <Skeleton className="h-4 w-56 mt-1" />
      </CardHeader>
      <CardContent>
        <Skeleton className="h-52 w-full mt-2" />
      </CardContent>
    </Card>
  );
}

// ---------------------------------------------------------------------------
// Error
// ---------------------------------------------------------------------------
interface RiskDistributionErrorProps {
  onRetry: () => void;
}
export function RiskDistributionError({ onRetry }: RiskDistributionErrorProps) {
  return (
    <Card>
      <CardContent className="pt-6">
        <ErrorState
          title="Could not load risk distribution"
          action={
            <Button variant="outline" size="sm" onClick={onRetry}>
              Retry
            </Button>
          }
        />
      </CardContent>
    </Card>
  );
}

// ---------------------------------------------------------------------------
// Chart
// ---------------------------------------------------------------------------
interface RiskDistributionProps {
  statistics: DashboardStatistics;
}

export function RiskDistribution({ statistics }: RiskDistributionProps) {
  const entries: DistributionEntry[] = statistics.risk_distribution ?? [];

  if (entries.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Risk Distribution</CardTitle>
          <CardDescription>Patient risk levels across all screenings</CardDescription>
        </CardHeader>
        <CardContent>
          <EmptyState
            icon={<PieIcon className="h-10 w-10" />}
            title="No distribution data"
            description="Risk distribution will appear after screenings are completed."
            className="border-none bg-transparent"
          />
        </CardContent>
      </Card>
    );
  }

  const chartData = entries.map((e) => ({
    label:    e.label.charAt(0).toUpperCase() + e.label.slice(1),
    count:    e.count,
    pct:      `${(e.pct * 100).toFixed(1)}%`,
    rawLabel: e.label,
  }));

  return (
    <Card>
      <CardHeader>
        <CardTitle>Risk Distribution</CardTitle>
        <CardDescription>Patient risk levels across all screenings</CardDescription>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart
            data={chartData}
            margin={{ top: 8, right: 16, left: 0, bottom: 0 }}
          >
            <CartesianGrid
              strokeDasharray="3 3"
              stroke="hsl(220 13% 88%)"
              vertical={false}
            />
            <XAxis
              dataKey="label"
              tick={{ fontSize: 12, fill: "hsl(220 9% 46%)" }}
              tickLine={false}
              axisLine={false}
            />
            <YAxis
              tick={{ fontSize: 12, fill: "hsl(220 9% 46%)" }}
              tickLine={false}
              axisLine={false}
              allowDecimals={false}
            />
            <Tooltip
              contentStyle={TOOLTIP_STYLE}
              formatter={riskTooltipFormatter as Parameters<typeof Tooltip>[0]["formatter"]}
            />
            <Bar dataKey="count" radius={[4, 4, 0, 0]}>
              {chartData.map((entry) => (
                <Cell
                  key={entry.rawLabel}
                  fill={fallbackColour(entry.rawLabel)}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>

        {/* Legend */}
        <div className="mt-4 flex flex-wrap gap-4 justify-center">
          {chartData.map((entry) => (
            <div key={entry.rawLabel} className="flex items-center gap-1.5">
              <span
                className="h-3 w-3 rounded-full shrink-0"
                style={{ backgroundColor: fallbackColour(entry.rawLabel) }}
                aria-hidden="true"
              />
              <span className="text-caption text-muted-foreground">
                {entry.label} — {entry.count} ({entry.pct})
              </span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
