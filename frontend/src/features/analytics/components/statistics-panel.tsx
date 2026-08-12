/**
 * statistics-panel.tsx
 *
 * Secondary analytics panel showing:
 *   - Gender distribution
 *   - Age distribution
 *
 * All values sourced from DashboardStatistics.
 * No clinical calculations performed here.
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
import { ErrorState } from "@/components/feedback";
import { Button } from "@/components/ui";
import type { DashboardStatistics, DistributionEntry } from "@/types";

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
// Tooltip formatter — typed without `any`
// ---------------------------------------------------------------------------
interface DistChartPayload {
  pct?: string;
}
interface DistTooltipProps {
  payload?: DistChartPayload;
}

function distTooltipFormatter(
  value: unknown,
  _name: unknown,
  props: DistTooltipProps
): [string, string] {
  const count = Number(value ?? 0);
  const pct   = props?.payload?.pct ?? "";
  return [`${count} (${pct})`, "Count"];
}

// ---------------------------------------------------------------------------
// Skeleton
// ---------------------------------------------------------------------------
export function StatisticsPanelSkeleton() {
  return (
    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
      {[0, 1].map((i) => (
        <Card key={i}>
          <CardHeader>
            <Skeleton className="h-5 w-36" />
            <Skeleton className="h-4 w-48 mt-1" />
          </CardHeader>
          <CardContent>
            <Skeleton className="h-44 w-full mt-2" />
          </CardContent>
        </Card>
      ))}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Error
// ---------------------------------------------------------------------------
interface StatisticsPanelErrorProps {
  onRetry: () => void;
}
export function StatisticsPanelError({ onRetry }: StatisticsPanelErrorProps) {
  return (
    <Card>
      <CardContent className="pt-6">
        <ErrorState
          title="Could not load statistics"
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
// Horizontal bar chart — reused for gender and age distributions
// ---------------------------------------------------------------------------
interface DistributionBarChartProps {
  data: DistributionEntry[];
  colour?: string;
  height?: number;
}

function DistributionBarChart({
  data,
  colour = "hsl(221 83% 53%)",
  height = 180,
}: DistributionBarChartProps) {
  const chartData = data.map((e) => ({
    label: e.label,
    count: e.count,
    pct:   `${(e.pct * 100).toFixed(1)}%`,
  }));

  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart
        data={chartData}
        layout="vertical"
        margin={{ top: 0, right: 48, left: 0, bottom: 0 }}
      >
        <CartesianGrid
          strokeDasharray="3 3"
          stroke="hsl(220 13% 88%)"
          horizontal={false}
        />
        <XAxis
          type="number"
          tick={{ fontSize: 11, fill: "hsl(220 9% 46%)" }}
          tickLine={false}
          axisLine={false}
          allowDecimals={false}
        />
        <YAxis
          type="category"
          dataKey="label"
          tick={{ fontSize: 11, fill: "hsl(220 9% 46%)" }}
          tickLine={false}
          axisLine={false}
          width={80}
        />
        <Tooltip
          contentStyle={TOOLTIP_STYLE}
          formatter={distTooltipFormatter as Parameters<typeof Tooltip>[0]["formatter"]}
        />
        <Bar dataKey="count" fill={colour} radius={[0, 4, 4, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

// ---------------------------------------------------------------------------
// Statistics Panel
// ---------------------------------------------------------------------------
interface StatisticsPanelProps {
  statistics: DashboardStatistics;
}

export function StatisticsPanel({ statistics }: StatisticsPanelProps) {
  const genderData = statistics.gender_distribution ?? [];
  const ageData    = statistics.age_distribution    ?? [];

  return (
    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
      {/* Gender distribution */}
      <Card>
        <CardHeader>
          <CardTitle>Gender Distribution</CardTitle>
          <CardDescription>Patient demographics by gender</CardDescription>
        </CardHeader>
        <CardContent>
          {genderData.length > 0 ? (
            <DistributionBarChart
              data={genderData}
              colour="hsl(199 89% 48%)"
            />
          ) : (
            <p className="text-body-sm text-muted-foreground text-center py-8">
              No gender data available yet.
            </p>
          )}
        </CardContent>
      </Card>

      {/* Age distribution */}
      <Card>
        <CardHeader>
          <CardTitle>Age Distribution</CardTitle>
          <CardDescription>Patient demographics by age group</CardDescription>
        </CardHeader>
        <CardContent>
          {ageData.length > 0 ? (
            <DistributionBarChart
              data={ageData}
              colour="hsl(142 71% 45%)"
            />
          ) : (
            <p className="text-body-sm text-muted-foreground text-center py-8">
              No age data available yet.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
