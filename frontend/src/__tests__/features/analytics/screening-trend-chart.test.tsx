/**
 * screening-trend-chart.test.tsx
 *
 * Tests for ScreeningTrendChart, ScreeningTrendSkeleton, ScreeningTrendError.
 *
 * recharts uses SVG and ResizeObserver which jsdom does not support.
 * We mock recharts at the module level so tests focus on data
 * and state logic, not chart rendering internals.
 */
import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import {
  ScreeningTrendChart,
  ScreeningTrendSkeleton,
  ScreeningTrendError,
} from "@/features/analytics/components/screening-trend-chart";
import type { DashboardTrends } from "@/types";

// ---------------------------------------------------------------------------
// Mock recharts — replace chart primitives with identifiable test nodes
// ---------------------------------------------------------------------------
jest.mock("recharts", () => ({
  LineChart:          ({ children }: { children: React.ReactNode }) => <div data-testid="line-chart">{children}</div>,
  Line:               () => null,
  XAxis:              () => null,
  YAxis:              () => null,
  CartesianGrid:      () => null,
  Tooltip:            () => null,
  Legend:             () => null,
  ResponsiveContainer:({ children }: { children: React.ReactNode }) => <div>{children}</div>,
}));

const mockTrends: DashboardTrends = {
  screenings_per_day: [
    { date: "2024-08-01", value: 42 },
    { date: "2024-08-02", value: 51 },
  ],
  new_patients_per_day: [
    { date: "2024-08-01", value: 8 },
    { date: "2024-08-02", value: 12 },
  ],
  average_score_trend: [],
  risk_trend:          [],
  ai_usage_trend:      [],
};

const emptyTrends: DashboardTrends = {
  screenings_per_day:   [],
  new_patients_per_day: [],
  average_score_trend:  [],
  risk_trend:           [],
  ai_usage_trend:       [],
};

describe("ScreeningTrendChart", () => {
  it("renders the card title", () => {
    render(<ScreeningTrendChart trends={mockTrends} days={30} />);
    expect(screen.getByText("Screening Activity")).toBeInTheDocument();
  });

  it("renders the days in the description", () => {
    render(<ScreeningTrendChart trends={mockTrends} days={30} />);
    expect(screen.getByText(/last 30 days/i)).toBeInTheDocument();
  });

  it("renders the line chart when data is present", () => {
    render(<ScreeningTrendChart trends={mockTrends} days={30} />);
    expect(screen.getByTestId("line-chart")).toBeInTheDocument();
  });

  it("renders empty state when no trend data exists", () => {
    render(<ScreeningTrendChart trends={emptyTrends} days={30} />);
    expect(screen.getByText("No activity yet")).toBeInTheDocument();
  });

  it("shows onboarding message in empty state", () => {
    render(<ScreeningTrendChart trends={emptyTrends} days={30} />);
    expect(
      screen.getByText(/Complete your first screening/i)
    ).toBeInTheDocument();
  });

  it("does not render the line chart in empty state", () => {
    render(<ScreeningTrendChart trends={emptyTrends} days={30} />);
    expect(screen.queryByTestId("line-chart")).not.toBeInTheDocument();
  });
});

describe("ScreeningTrendSkeleton", () => {
  it("renders without crashing", () => {
    const { container } = render(<ScreeningTrendSkeleton />);
    expect(container.firstChild).toBeInTheDocument();
  });
});

describe("ScreeningTrendError", () => {
  it("renders the error title", () => {
    render(<ScreeningTrendError onRetry={jest.fn()} />);
    expect(screen.getByText("Could not load trend data")).toBeInTheDocument();
  });

  it("calls onRetry when Retry is clicked", () => {
    const onRetry = jest.fn();
    render(<ScreeningTrendError onRetry={onRetry} />);
    fireEvent.click(screen.getByRole("button", { name: /Retry/i }));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });
});
