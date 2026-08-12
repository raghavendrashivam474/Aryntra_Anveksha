/**
 * risk-distribution.test.tsx
 *
 * Tests for RiskDistribution, RiskDistributionSkeleton, RiskDistributionError.
 * recharts mocked for jsdom compatibility.
 */
import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import {
  RiskDistribution,
  RiskDistributionSkeleton,
  RiskDistributionError,
} from "@/features/analytics/components/risk-distribution";
import type { DashboardStatistics } from "@/types";

// ---------------------------------------------------------------------------
// Mock recharts
// ---------------------------------------------------------------------------
jest.mock("recharts", () => ({
  BarChart:           ({ children }: { children: React.ReactNode }) => <div data-testid="bar-chart">{children}</div>,
  Bar:                () => null,
  Cell:               () => null,
  XAxis:              () => null,
  YAxis:              () => null,
  CartesianGrid:      () => null,
  Tooltip:            () => null,
  ResponsiveContainer:({ children }: { children: React.ReactNode }) => <div>{children}</div>,
}));

const mockStatistics: DashboardStatistics = {
  risk_distribution: [
    { label: "low",    count: 140, pct: 0.55 },
    { label: "medium", count: 80,  pct: 0.31 },
    { label: "high",   count: 36,  pct: 0.14 },
  ],
  gender_distribution:        [],
  age_distribution:           [],
  category_distribution:      [],
  recommendation_frequency:   [],
};

const emptyStatistics: DashboardStatistics = {
  risk_distribution:          [],
  gender_distribution:        [],
  age_distribution:           [],
  category_distribution:      [],
  recommendation_frequency:   [],
};

describe("RiskDistribution", () => {
  it("renders the card title", () => {
    render(<RiskDistribution statistics={mockStatistics} />);
    expect(screen.getByText("Risk Distribution")).toBeInTheDocument();
  });

  it("renders the bar chart when data exists", () => {
    render(<RiskDistribution statistics={mockStatistics} />);
    expect(screen.getByTestId("bar-chart")).toBeInTheDocument();
  });

  it("renders legend entries for each risk level from backend", () => {
    render(<RiskDistribution statistics={mockStatistics} />);
    // Labels come from the backend — frontend only capitalises first letter
    expect(screen.getByText(/Low/)).toBeInTheDocument();
    expect(screen.getByText(/Medium/)).toBeInTheDocument();
    expect(screen.getByText(/High/)).toBeInTheDocument();
  });

  it("renders count and percentage from backend in legend", () => {
    render(<RiskDistribution statistics={mockStatistics} />);
    // 0.55 * 100 = 55.0%
    expect(screen.getByText(/140.*55\.0%/)).toBeInTheDocument();
  });

  it("renders empty state when no distribution data", () => {
    render(<RiskDistribution statistics={emptyStatistics} />);
    expect(screen.getByText("No distribution data")).toBeInTheDocument();
  });

  it("does not render the bar chart in empty state", () => {
    render(<RiskDistribution statistics={emptyStatistics} />);
    expect(screen.queryByTestId("bar-chart")).not.toBeInTheDocument();
  });

  it("shows descriptive message in empty state", () => {
    render(<RiskDistribution statistics={emptyStatistics} />);
    expect(
      screen.getByText(/Risk distribution will appear after screenings/i)
    ).toBeInTheDocument();
  });
});

describe("RiskDistributionSkeleton", () => {
  it("renders without crashing", () => {
    const { container } = render(<RiskDistributionSkeleton />);
    expect(container.firstChild).toBeInTheDocument();
  });
});

describe("RiskDistributionError", () => {
  it("renders the error title", () => {
    render(<RiskDistributionError onRetry={jest.fn()} />);
    expect(screen.getByText("Could not load risk distribution")).toBeInTheDocument();
  });

  it("calls onRetry when Retry is clicked", () => {
    const onRetry = jest.fn();
    render(<RiskDistributionError onRetry={onRetry} />);
    fireEvent.click(screen.getByRole("button", { name: /Retry/i }));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });
});
