/**
 * dashboard-shell.test.tsx
 *
 * Integration tests for DashboardShell.
 * Mocks all four hooks. Verifies routing of loading / error / empty / success
 * states and that sections fail independently.
 */
import React from "react";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { DashboardShell } from "@/features/analytics/dashboard-shell";

// ---------------------------------------------------------------------------
// Mock all dashboard hooks
// ---------------------------------------------------------------------------
jest.mock("@/hooks", () => ({
  useDashboardSummary:    jest.fn(),
  useDashboardStatistics: jest.fn(),
  useDashboardTrends:     jest.fn(),
}));

// Mock useQueryClient — used for manual refresh
jest.mock("@tanstack/react-query", () => ({
  useQueryClient: () => ({
    invalidateQueries: jest.fn().mockResolvedValue(undefined),
  }),
}));

// Mock recharts for jsdom
jest.mock("recharts", () => ({
  LineChart:          ({ children }: { children: React.ReactNode }) => <div data-testid="line-chart">{children}</div>,
  Line:               () => null,
  BarChart:           ({ children }: { children: React.ReactNode }) => <div data-testid="bar-chart">{children}</div>,
  Bar:                () => null,
  Cell:               () => null,
  XAxis:              () => null,
  YAxis:              () => null,
  CartesianGrid:      () => null,
  Tooltip:            () => null,
  Legend:             () => null,
  ResponsiveContainer:({ children }: { children: React.ReactNode }) => <div>{children}</div>,
}));

import {
  useDashboardSummary,
  useDashboardStatistics,
  useDashboardTrends,
} from "@/hooks";

const mockSummary    = useDashboardSummary    as jest.MockedFunction<typeof useDashboardSummary>;
const mockStatistics = useDashboardStatistics as jest.MockedFunction<typeof useDashboardStatistics>;
const mockTrends     = useDashboardTrends     as jest.MockedFunction<typeof useDashboardTrends>;

// ---------------------------------------------------------------------------
// Fixture data
// ---------------------------------------------------------------------------
const summaryData = {
  total_patients:   500,
  total_screenings: 1200,
  average_risk:     0.35,
  high_risk_pct:    0.18,
  ai_usage_pct:     0.72,
  average_score:    48.2,
  completion_rate:  0.88,
  generated_at:     "2024-08-01T09:00:00Z",
};

const statisticsData = {
  risk_distribution: [
    { label: "low",    count: 700, pct: 0.58 },
    { label: "medium", count: 350, pct: 0.29 },
    { label: "high",   count: 150, pct: 0.13 },
  ],
  gender_distribution:      [{ label: "male", count: 600, pct: 0.50 }],
  age_distribution:         [{ label: "31-45", count: 400, pct: 0.33 }],
  category_distribution:    [],
  recommendation_frequency: [],
};

const trendsData = {
  screenings_per_day:   [{ date: "2024-08-01", value: 40 }],
  new_patients_per_day: [{ date: "2024-08-01", value: 10 }],
  average_score_trend:  [],
  risk_trend:           [],
  ai_usage_trend:       [],
};

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------
function makeHookReturn<T>(overrides: Partial<{
  data: T;
  isLoading: boolean;
  isError: boolean;
  isSuccess: boolean;
  error: Error | null;
  refetch: jest.Mock;
}>) {
  return {
    data:      undefined,
    isLoading: false,
    isError:   false,
    isSuccess: false,
    error:     null,
    refetch:   jest.fn(),
    ...overrides,
  };
}

function setupAllSuccess() {
  mockSummary.mockReturnValue(
    makeHookReturn({ data: summaryData, isSuccess: true })
  );
  mockStatistics.mockReturnValue(
    makeHookReturn({ data: statisticsData, isSuccess: true })
  );
  mockTrends.mockReturnValue(
    makeHookReturn({ data: trendsData, isSuccess: true })
  );
}

function setupAllLoading() {
  mockSummary.mockReturnValue(makeHookReturn({ isLoading: true }));
  mockStatistics.mockReturnValue(makeHookReturn({ isLoading: true }));
  mockTrends.mockReturnValue(makeHookReturn({ isLoading: true }));
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------
describe("DashboardShell", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  // ── Header always renders ────────────────────────────────────────────────
  describe("Header", () => {
    it("always renders the Dashboard title", () => {
      setupAllLoading();
      render(<DashboardShell />);
      expect(screen.getByText("Dashboard")).toBeInTheDocument();
    });

    it("renders the time-range selector regardless of data state", () => {
      setupAllLoading();
      render(<DashboardShell />);
      expect(screen.getByText("7d")).toBeInTheDocument();
      expect(screen.getByText("30d")).toBeInTheDocument();
      expect(screen.getByText("90d")).toBeInTheDocument();
    });

    it("renders the Refresh button", () => {
      setupAllLoading();
      render(<DashboardShell />);
      expect(
        screen.getByRole("button", { name: /Refresh dashboard data/i })
      ).toBeInTheDocument();
    });
  });

  // ── Loading states ───────────────────────────────────────────────────────
  describe("Loading states", () => {
    it("shows skeleton placeholders while loading", () => {
      setupAllLoading();
      render(<DashboardShell />);
      expect(screen.queryByText("Total Patients")).not.toBeInTheDocument();
    });
  });

  // ── Success state ────────────────────────────────────────────────────────
  describe("Success state", () => {
    it("renders KPI cards with backend values", () => {
      setupAllSuccess();
      render(<DashboardShell />);
      expect(screen.getByText("500")).toBeInTheDocument();
      expect(screen.getByText("1,200")).toBeInTheDocument();
    });

    it("renders the trend chart", () => {
      setupAllSuccess();
      render(<DashboardShell />);
      expect(screen.getByTestId("line-chart")).toBeInTheDocument();
    });

    it("renders the risk distribution chart", () => {
      setupAllSuccess();
      render(<DashboardShell />);
      const charts = screen.getAllByTestId("bar-chart");
      expect(charts.length).toBeGreaterThan(0);
    });

    it("renders all five KPI labels", () => {
      setupAllSuccess();
      render(<DashboardShell />);
      expect(screen.getByText("Total Patients")).toBeInTheDocument();
      expect(screen.getByText("Total Screenings")).toBeInTheDocument();
      expect(screen.getByText("High Risk")).toBeInTheDocument();
      expect(screen.getByText("AI Enhanced")).toBeInTheDocument();
      expect(screen.getByText("Completion Rate")).toBeInTheDocument();
    });
  });

  // ── Empty state ──────────────────────────────────────────────────────────
  describe("Empty state", () => {
    it("shows empty state when system has no patients and no screenings", () => {
      mockSummary.mockReturnValue(
        makeHookReturn({
          data: { ...summaryData, total_patients: 0, total_screenings: 0 },
          isSuccess: true,
        })
      );
      mockStatistics.mockReturnValue(
        makeHookReturn({ isSuccess: true, data: statisticsData })
      );
      mockTrends.mockReturnValue(
        makeHookReturn({ isSuccess: true, data: trendsData })
      );

      render(<DashboardShell />);
      expect(screen.getByText("No data yet")).toBeInTheDocument();
    });

    it("does not show KPI cards in empty state", () => {
      mockSummary.mockReturnValue(
        makeHookReturn({
          data: { ...summaryData, total_patients: 0, total_screenings: 0 },
          isSuccess: true,
        })
      );
      mockStatistics.mockReturnValue(
        makeHookReturn({ isSuccess: true, data: statisticsData })
      );
      mockTrends.mockReturnValue(
        makeHookReturn({ isSuccess: true, data: trendsData })
      );

      render(<DashboardShell />);
      expect(screen.queryByText("Total Patients")).not.toBeInTheDocument();
    });
  });

  // ── Independent section failure ──────────────────────────────────────────
  describe("Independent section failure", () => {
    it("shows summary error but still renders trend chart", () => {
      mockSummary.mockReturnValue(
        makeHookReturn({ isError: true, error: new Error("summary failed") })
      );
      mockStatistics.mockReturnValue(
        makeHookReturn({ data: statisticsData, isSuccess: true })
      );
      mockTrends.mockReturnValue(
        makeHookReturn({ data: trendsData, isSuccess: true })
      );

      render(<DashboardShell />);
      expect(screen.getByText("Could not load summary")).toBeInTheDocument();
      expect(screen.getByTestId("line-chart")).toBeInTheDocument();
    });

    it("shows trend error but still renders risk distribution", () => {
      mockSummary.mockReturnValue(
        makeHookReturn({ data: summaryData, isSuccess: true })
      );
      mockStatistics.mockReturnValue(
        makeHookReturn({ data: statisticsData, isSuccess: true })
      );
      mockTrends.mockReturnValue(
        makeHookReturn({ isError: true, error: new Error("trends failed") })
      );

      render(<DashboardShell />);
      expect(screen.getByText("Could not load trend data")).toBeInTheDocument();
      expect(screen.getAllByTestId("bar-chart").length).toBeGreaterThan(0);
    });
  });

  // ── Time range selection ─────────────────────────────────────────────────
  describe("Time range selection", () => {
    it("changes selected day range when a button is clicked", () => {
      setupAllSuccess();
      render(<DashboardShell />);

      const btn7d = screen.getByText("7d");
      fireEvent.click(btn7d);
      expect(btn7d).toHaveAttribute("aria-pressed", "true");
      expect(screen.getByText("30d")).toHaveAttribute("aria-pressed", "false");
    });
  });

  // ── Refresh ───────────────────────────────────────────────────────────────
  describe("Refresh", () => {
    it("refresh button is clickable and does not crash", async () => {
      setupAllSuccess();
      render(<DashboardShell />);

      const refreshBtn = screen.getByRole("button", { name: /Refresh dashboard data/i });
      fireEvent.click(refreshBtn);

      await waitFor(() => {
        expect(refreshBtn).not.toBeDisabled();
      });
    });
  });
});
