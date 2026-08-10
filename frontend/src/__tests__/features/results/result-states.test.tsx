/**
 * result-states.test.tsx
 * Tests for error/empty state components.
 * Uses plain anchor tags — no next/link mock required.
 */
import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import {
  MissingSessionState,
  ResultNotFoundState,
  ResultsAPIErrorState,
} from "@/features/results/components/results-error-states";

describe("MissingSessionState", () => {
  it("renders a useful message", () => {
    render(<MissingSessionState />);
    expect(screen.getByText("Screening Result Not Found")).toBeInTheDocument();
  });

  it("provides a Start New Screening action", () => {
    render(<MissingSessionState />);
    expect(
      screen.getByRole("link", { name: /Start New Screening/i })
    ).toBeInTheDocument();
  });

  it("links to the screening page", () => {
    render(<MissingSessionState />);
    const link = screen.getByRole("link", { name: /Start New Screening/i });
    expect(link).toHaveAttribute("href", "/screening");
  });
});

describe("ResultNotFoundState", () => {
  it("renders not found message", () => {
    render(<ResultNotFoundState sessionId="abc-123" />);
    expect(screen.getByText("Result Not Available")).toBeInTheDocument();
  });

  it("displays the session id for reference", () => {
    render(<ResultNotFoundState sessionId="abc-123" />);
    expect(screen.getByText(/abc-123/)).toBeInTheDocument();
  });

  it("provides a Start New Screening action", () => {
    render(<ResultNotFoundState sessionId="abc-123" />);
    expect(
      screen.getByRole("link", { name: /Start New Screening/i })
    ).toBeInTheDocument();
  });
});

describe("ResultsAPIErrorState", () => {
  it("renders an error message", () => {
    render(<ResultsAPIErrorState onRetry={() => {}} />);
    expect(screen.getByText("Unable to Load Results")).toBeInTheDocument();
  });

  it("calls onRetry when Try Again is clicked", () => {
    const retry = jest.fn();
    render(<ResultsAPIErrorState onRetry={retry} />);
    fireEvent.click(screen.getByRole("button", { name: /Try Again/i }));
    expect(retry).toHaveBeenCalledTimes(1);
  });

  it("provides Start New Screening as an alternative", () => {
    render(<ResultsAPIErrorState onRetry={() => {}} />);
    expect(
      screen.getByRole("link", { name: /Start New Screening/i })
    ).toBeInTheDocument();
  });
});
