/**
 * dashboard-empty-state.test.tsx
 *
 * Verifies the zero-data onboarding state is distinct from an error state.
 * Component uses a plain <a> tag — no next/link mock needed.
 */
import React from "react";
import { render, screen } from "@testing-library/react";
import { DashboardEmptyState } from "@/features/analytics/components/dashboard-empty-state";

describe("DashboardEmptyState", () => {
  it("renders the no-data title", () => {
    render(<DashboardEmptyState />);
    expect(screen.getByText("No data yet")).toBeInTheDocument();
  });

  it("renders the onboarding description", () => {
    render(<DashboardEmptyState />);
    expect(
      screen.getByText(/The dashboard will populate once screenings are completed/i)
    ).toBeInTheDocument();
  });

  it("provides a Start First Screening call-to-action", () => {
    render(<DashboardEmptyState />);
    expect(
      screen.getByRole("link", { name: /Start First Screening/i })
    ).toBeInTheDocument();
  });

  it("links to the screening route", () => {
    render(<DashboardEmptyState />);
    expect(
      screen.getByRole("link", { name: /Start First Screening/i })
    ).toHaveAttribute("href", "/screening");
  });
});
