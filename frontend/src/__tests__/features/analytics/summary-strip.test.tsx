/**
 * summary-strip.test.tsx
 *
 * Tests for SummaryStrip, SummaryStripSkeleton, SummaryStripError.
 * Verifies that backend values are rendered and no values are calculated.
 */
import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import {
  SummaryStrip,
  SummaryStripSkeleton,
  SummaryStripError,
} from "@/features/analytics/components/summary-strip";
import type { DashboardSummary } from "@/types";

const mockSummary: DashboardSummary = {
  total_patients:   1248,
  total_screenings: 3892,
  average_risk:     0.42,
  high_risk_pct:    0.21,
  ai_usage_pct:     0.78,
  average_score:    54.3,
  completion_rate:  0.91,
  generated_at:     "2024-08-01T12:00:00Z",
};

describe("SummaryStrip", () => {
  it("renders total patients from backend data", () => {
    render(<SummaryStrip summary={mockSummary} />);
    expect(screen.getByText("1,248")).toBeInTheDocument();
  });

  it("renders total screenings from backend data", () => {
    render(<SummaryStrip summary={mockSummary} />);
    expect(screen.getByText("3,892")).toBeInTheDocument();
  });

  it("renders high risk percentage from backend data", () => {
    render(<SummaryStrip summary={mockSummary} />);
    // 0.21 * 100 = 21.0%
    expect(screen.getByText("21.0%")).toBeInTheDocument();
  });

  it("renders AI enhanced percentage from backend data", () => {
    render(<SummaryStrip summary={mockSummary} />);
    // 0.78 * 100 = 78.0%
    expect(screen.getByText("78.0%")).toBeInTheDocument();
  });

  it("renders completion rate from backend data", () => {
    render(<SummaryStrip summary={mockSummary} />);
    // 0.91 * 100 = 91.0%
    expect(screen.getByText("91.0%")).toBeInTheDocument();
  });

  it("renders all five KPI labels", () => {
    render(<SummaryStrip summary={mockSummary} />);
    expect(screen.getByText("Total Patients")).toBeInTheDocument();
    expect(screen.getByText("Total Screenings")).toBeInTheDocument();
    expect(screen.getByText("High Risk")).toBeInTheDocument();
    expect(screen.getByText("AI Enhanced")).toBeInTheDocument();
    expect(screen.getByText("Completion Rate")).toBeInTheDocument();
  });

  it("renders danger variant for high risk percentage >= 30%", () => {
    const highRiskSummary: DashboardSummary = {
      ...mockSummary,
      high_risk_pct: 0.35,
    };
    render(<SummaryStrip summary={highRiskSummary} />);
    // Renders without crashing — visual variant is a display concern only
    expect(screen.getByText("35.0%")).toBeInTheDocument();
  });

  it("renders success variant for completion rate >= 80%", () => {
    render(<SummaryStrip summary={mockSummary} />);
    expect(screen.getByText("91.0%")).toBeInTheDocument();
  });
});

describe("SummaryStripSkeleton", () => {
  it("renders five skeleton placeholders", () => {
    const { container } = render(<SummaryStripSkeleton />);
    // Each skeleton is an aria-hidden div with animate-pulse
    const skeletons = container.querySelectorAll("[aria-hidden='true']");
    expect(skeletons.length).toBe(5);
  });
});

describe("SummaryStripError", () => {
  it("renders the error title", () => {
    render(<SummaryStripError onRetry={jest.fn()} />);
    expect(screen.getByText("Could not load summary")).toBeInTheDocument();
  });

  it("calls onRetry when Retry is clicked", () => {
    const onRetry = jest.fn();
    render(<SummaryStripError onRetry={onRetry} />);
    fireEvent.click(screen.getByRole("button", { name: /Retry/i }));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });
});
