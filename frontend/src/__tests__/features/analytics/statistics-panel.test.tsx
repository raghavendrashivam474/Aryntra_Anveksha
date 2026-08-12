/**
 * statistics-panel.test.tsx
 *
 * Tests for StatisticsPanel, StatisticsPanelSkeleton, StatisticsPanelError.
 * recharts mocked for jsdom compatibility.
 */
import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import {
  StatisticsPanel,
  StatisticsPanelSkeleton,
  StatisticsPanelError,
} from "@/features/analytics/components/statistics-panel";
import type { DashboardStatistics } from "@/types";

// ---------------------------------------------------------------------------
// Mock recharts
// ---------------------------------------------------------------------------
jest.mock("recharts", () => ({
  BarChart:           ({ children }: { children: React.ReactNode }) => <div data-testid="bar-chart">{children}</div>,
  Bar:                () => null,
  XAxis:              () => null,
  YAxis:              () => null,
  CartesianGrid:      () => null,
  Tooltip:            () => null,
  ResponsiveContainer:({ children }: { children: React.ReactNode }) => <div>{children}</div>,
}));

const mockStatistics: DashboardStatistics = {
  risk_distribution: [],
  gender_distribution: [
    { label: "male",   count: 620, pct: 0.50 },
    { label: "female", count: 540, pct: 0.43 },
    { label: "other",  count: 88,  pct: 0.07 },
  ],
  age_distribution: [
    { label: "18-30", count: 210, pct: 0.17 },
    { label: "31-45", count: 480, pct: 0.38 },
    { label: "46-60", count: 390, pct: 0.31 },
    { label: "60+",   count: 168, pct: 0.14 },
  ],
  category_distribution:    [],
  recommendation_frequency: [],
};

const emptyStatistics: DashboardStatistics = {
  risk_distribution:        [],
  gender_distribution:      [],
  age_distribution:         [],
  category_distribution:    [],
  recommendation_frequency: [],
};

describe("StatisticsPanel", () => {
  it("renders Gender Distribution card title", () => {
    render(<StatisticsPanel statistics={mockStatistics} />);
    expect(screen.getByText("Gender Distribution")).toBeInTheDocument();
  });

  it("renders Age Distribution card title", () => {
    render(<StatisticsPanel statistics={mockStatistics} />);
    expect(screen.getByText("Age Distribution")).toBeInTheDocument();
  });

  it("renders bar charts when gender and age data exist", () => {
    render(<StatisticsPanel statistics={mockStatistics} />);
    const charts = screen.getAllByTestId("bar-chart");
    expect(charts.length).toBe(2);
  });

  it("shows no-data message for gender when distribution is empty", () => {
    render(<StatisticsPanel statistics={emptyStatistics} />);
    expect(
      screen.getByText("No gender data available yet.")
    ).toBeInTheDocument();
  });

  it("shows no-data message for age when distribution is empty", () => {
    render(<StatisticsPanel statistics={emptyStatistics} />);
    expect(
      screen.getByText("No age data available yet.")
    ).toBeInTheDocument();
  });

  it("does not render charts when data is empty", () => {
    render(<StatisticsPanel statistics={emptyStatistics} />);
    expect(screen.queryByTestId("bar-chart")).not.toBeInTheDocument();
  });
});

describe("StatisticsPanelSkeleton", () => {
  it("renders without crashing", () => {
    const { container } = render(<StatisticsPanelSkeleton />);
    expect(container.firstChild).toBeInTheDocument();
  });

  it("renders two skeleton cards", () => {
    const { container } = render(<StatisticsPanelSkeleton />);
    // Two Card elements in the grid
    const cards = container.querySelectorAll(".rounded-xl");
    expect(cards.length).toBe(2);
  });
});

describe("StatisticsPanelError", () => {
  it("renders the error title", () => {
    render(<StatisticsPanelError onRetry={jest.fn()} />);
    expect(screen.getByText("Could not load statistics")).toBeInTheDocument();
  });

  it("calls onRetry when Retry is clicked", () => {
    const onRetry = jest.fn();
    render(<StatisticsPanelError onRetry={onRetry} />);
    fireEvent.click(screen.getByRole("button", { name: /Retry/i }));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });
});
