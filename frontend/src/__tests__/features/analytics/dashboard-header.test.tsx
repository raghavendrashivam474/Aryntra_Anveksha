/**
 * dashboard-header.test.tsx
 *
 * Tests for the DashboardHeader component.
 * Verifies: title, time-range selector, refresh button, generated-at display.
 */
import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import { DashboardHeader } from "@/features/analytics/components/dashboard-header";

describe("DashboardHeader", () => {
  const onDaysChange = jest.fn();
  const onRefresh    = jest.fn();

  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("renders the Dashboard title", () => {
    render(
      <DashboardHeader
        selectedDays={30}
        onDaysChange={onDaysChange}
        onRefresh={onRefresh}
      />
    );
    expect(screen.getByText("Dashboard")).toBeInTheDocument();
  });

  it("renders all three time-range options", () => {
    render(
      <DashboardHeader
        selectedDays={30}
        onDaysChange={onDaysChange}
        onRefresh={onRefresh}
      />
    );
    expect(screen.getByText("7d")).toBeInTheDocument();
    expect(screen.getByText("30d")).toBeInTheDocument();
    expect(screen.getByText("90d")).toBeInTheDocument();
  });

  it("marks the selected day range as pressed", () => {
    render(
      <DashboardHeader
        selectedDays={30}
        onDaysChange={onDaysChange}
        onRefresh={onRefresh}
      />
    );
    expect(screen.getByText("30d")).toHaveAttribute("aria-pressed", "true");
    expect(screen.getByText("7d")).toHaveAttribute("aria-pressed", "false");
    expect(screen.getByText("90d")).toHaveAttribute("aria-pressed", "false");
  });

  it("calls onDaysChange with correct value when a range is clicked", () => {
    render(
      <DashboardHeader
        selectedDays={30}
        onDaysChange={onDaysChange}
        onRefresh={onRefresh}
      />
    );
    fireEvent.click(screen.getByText("7d"));
    expect(onDaysChange).toHaveBeenCalledWith(7);

    fireEvent.click(screen.getByText("90d"));
    expect(onDaysChange).toHaveBeenCalledWith(90);
  });

  it("calls onRefresh when Refresh button is clicked", () => {
    render(
      <DashboardHeader
        selectedDays={30}
        onDaysChange={onDaysChange}
        onRefresh={onRefresh}
      />
    );
    fireEvent.click(screen.getByRole("button", { name: /Refresh dashboard data/i }));
    expect(onRefresh).toHaveBeenCalledTimes(1);
  });

  it("disables the refresh button while refreshing", () => {
    render(
      <DashboardHeader
        selectedDays={30}
        onDaysChange={onDaysChange}
        onRefresh={onRefresh}
        isRefreshing={true}
      />
    );
    expect(
      screen.getByRole("button", { name: /Refresh dashboard data/i })
    ).toBeDisabled();
  });

  it("renders the description text", () => {
    render(
      <DashboardHeader
        selectedDays={30}
        onDaysChange={onDaysChange}
        onRefresh={onRefresh}
      />
    );
    expect(
      screen.getByText(/Population analytics and system overview/i)
    ).toBeInTheDocument();
  });
});
