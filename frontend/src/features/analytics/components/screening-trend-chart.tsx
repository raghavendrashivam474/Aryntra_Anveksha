/**
 * screening-trend-chart.tsx
 *
 * Line chart: screenings over time + new patients over time.
 * Data source: DashboardTrends.screenings_per_day
 *              DashboardTrends.new_patients_per_day
 *
 * Uses recharts (already installed).
 * This component ONLY visualises — it does not interpret clinical meaning.
 */
"use client";

import React from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui";
import { Skeleton } from "@/components/feedback/loading";
import { EmptyState } from "@/components/feedback";
import { ErrorState } from "@/components/feedback";
import { Button } from "@/components/ui";
import { TrendingUp } from "lucide-react";
import type { DashboardTrends } from "@/types";

// ---------------------------------------------------------------------------
// Merge screenings_per_day and new_patients_per_day by date
// ---------------------------------------------------------------------------
interface ChartPoint {
  date: string;
  screenings: number;
  newPatients: number;
}

function mergePoints(trends: DashboardTrends): ChartPoint[] {
  const map = new Map<string, ChartPoint>();

  for (const pt of trends.screenings_per_day ?? []) {
    map.set(pt.date, {
      date: formatChartDate(pt.date),
      screenings: pt.value,
      newPatients: 0,
    });
  }

  for (const pt of trends.new_patients_per_day ?? []) {
    const key = pt.date;
    const existing = map.get(key);
    if (existing) {
      existing.newPatients = pt.value;
    } else {
      map.set(key, {
        date: formatChartDate(pt.date),
        screenings: 0,
        newPatients: pt.value,
      });
    }
  }

  return Array.from(map.values());
}

function formatChartDate(iso: string): string {
  try {
    return new Intl.DateTimeFormat("en-IN", {
      day: "2-digit",
      month: "short",
    }).format(new Date(iso));
  } catch {
    return iso;
  }
}

// ---------------------------------------------------------------------------
// Skeleton
// ---------------------------------------------------------------------------
export function ScreeningTrendSkeleton() {
  return (
    <Card>
      <CardHeader>
        <Skeleton className="h-5 w-48" />
        <Skeleton className="h-4 w-64 mt-1" />
      </CardHeader>
      <CardContent>
        <Skeleton className="h-64 w-full mt-2" />
      </CardContent>
    </Card>
  );
}

// ---------------------------------------------------------------------------
// Error
// ---------------------------------------------------------------------------
interface ScreeningTrendErrorProps {
  onRetry: () => void;
}
export function ScreeningTrendError({ onRetry }: ScreeningTrendErrorProps) {
  return (
    <Card>
      <CardContent className="pt-6">
        <ErrorState
          title="Could not load trend data"
          description="Screening activity chart is unavailable."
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
interface ScreeningTrendChartProps {
  trends: DashboardTrends;
  days: number;
}

export function ScreeningTrendChart({ trends, days }: ScreeningTrendChartProps) {
  const data = mergePoints(trends);

  if (data.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Screening Activity</CardTitle>
          <CardDescription>Screenings and new patients over the last {days} days</CardDescription>
        </CardHeader>
        <CardContent>
          <EmptyState
            icon={<TrendingUp className="h-10 w-10" />}
            title="No activity yet"
            description="Complete your first screening to begin building trend data."
            className="border-none bg-transparent"
          />
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Screening Activity</CardTitle>
        <CardDescription>
          Screenings and new patients — last {days} days
        </CardDescription>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={280}>
          <LineChart
            data={data}
            margin={{ top: 8, right: 16, left: 0, bottom: 0 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(220 13% 88%)" />
            <XAxis
              dataKey="date"
              tick={{ fontSize: 12, fill: "hsl(220 9% 46%)" }}
              tickLine={false}
              axisLine={false}
              interval="preserveStartEnd"
            />
            <YAxis
              tick={{ fontSize: 12, fill: "hsl(220 9% 46%)" }}
              tickLine={false}
              axisLine={false}
              allowDecimals={false}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "hsl(0 0% 100%)",
                border: "1px solid hsl(220 13% 88%)",
                borderRadius: "0.5rem",
                fontSize: "0.8125rem",
              }}
            />
            <Legend
              wrapperStyle={{ fontSize: "0.8125rem", paddingTop: "1rem" }}
            />
            <Line
              type="monotone"
              dataKey="screenings"
              name="Screenings"
              stroke="hsl(221 83% 53%)"
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4 }}
            />
            <Line
              type="monotone"
              dataKey="newPatients"
              name="New Patients"
              stroke="hsl(142 71% 45%)"
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
