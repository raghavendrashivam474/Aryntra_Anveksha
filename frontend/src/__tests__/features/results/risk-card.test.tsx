/**
 * risk-card.test.tsx
 *
 * Tests for the RiskCard component.
 * Uses DeterministicAssessment type from @/types:
 *   risk_level: string  (not risk_score, not classification)
 *   score: number       (not risk_score)
 */
import React from "react";
import { render, screen } from "@testing-library/react";
import { RiskCard } from "@/features/results/components/risk-card";
import type { DeterministicAssessment } from "@/types";

const mediumAssessment: DeterministicAssessment = {
  risk_level: "medium",
  score: 62,
};

describe("RiskCard", () => {
  it("displays the backend risk level without modification", () => {
    render(
      <RiskCard deterministicAssessment={mediumAssessment} aiEnhanced={false} />
    );
    expect(screen.getByText("Medium Risk")).toBeInTheDocument();
  });

  it("displays the backend score as n / 100", () => {
    render(
      <RiskCard deterministicAssessment={mediumAssessment} aiEnhanced={false} />
    );
    expect(screen.getByText("62")).toBeInTheDocument();
    expect(screen.getByText("/ 100")).toBeInTheDocument();
  });

  it("shows AI Enhanced badge when ai_enhanced is true", () => {
    render(
      <RiskCard deterministicAssessment={mediumAssessment} aiEnhanced={true} />
    );
    expect(
      screen.getByLabelText("AI enhanced assessment")
    ).toBeInTheDocument();
  });

  it("does not show AI badge when ai_enhanced is false", () => {
    render(
      <RiskCard deterministicAssessment={mediumAssessment} aiEnhanced={false} />
    );
    expect(
      screen.queryByLabelText("AI enhanced assessment")
    ).not.toBeInTheDocument();
  });

  it("displays HIGH risk level correctly", () => {
    render(
      <RiskCard
        deterministicAssessment={{ risk_level: "high", score: 88 }}
        aiEnhanced={false}
      />
    );
    expect(screen.getByText("High Risk")).toBeInTheDocument();
  });

  it("displays LOW risk level correctly", () => {
    render(
      <RiskCard
        deterministicAssessment={{ risk_level: "low", score: 20 }}
        aiEnhanced={false}
      />
    );
    expect(screen.getByText("Low Risk")).toBeInTheDocument();
  });

  it("renders an accessible progress bar", () => {
    render(
      <RiskCard deterministicAssessment={mediumAssessment} aiEnhanced={false} />
    );
    const bar = screen.getByRole("progressbar");
    expect(bar).toHaveAttribute("aria-valuenow", "62");
    expect(bar).toHaveAttribute("aria-valuemin", "0");
    expect(bar).toHaveAttribute("aria-valuemax", "100");
  });

  it("honours backend risk_level regardless of score value", () => {
    // Backend said LOW even if score is 62 — frontend must display LOW
    render(
      <RiskCard
        deterministicAssessment={{ risk_level: "low", score: 62 }}
        aiEnhanced={false}
      />
    );
    expect(screen.getByText("Low Risk")).toBeInTheDocument();
    expect(screen.queryByText("Medium Risk")).not.toBeInTheDocument();
    expect(screen.queryByText("High Risk")).not.toBeInTheDocument();
  });
});
