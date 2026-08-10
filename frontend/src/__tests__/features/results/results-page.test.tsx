/**
 * results-page.test.tsx
 *
 * Integration tests for ResultsShell.
 * Mocks useScreeningResult only.
 * No next/link mock — shell uses plain anchor tags.
 */
import React from "react";
import { render, screen } from "@testing-library/react";
import { ResultsShell } from "@/features/results/results-shell";

jest.mock("@/features/results/hooks/use-results", () => ({
  useScreeningResult: jest.fn(),
}));

import { useScreeningResult } from "@/features/results/hooks/use-results";

const mockUseResults = useScreeningResult as jest.MockedFunction<
  typeof useScreeningResult
>;

const successResult = {
  session: {
    id: "ses_abc123",
    patient_id: "pat_xyz",
    started_at: "2024-01-15T10:00:00Z",
    completed_at: "2024-01-15T10:30:00Z",
    status: "completed" as const,
    overall_score: 82,
    risk_level: "high" as const,
  },
  assessment: {
    id: "asmnt_001",
    session_id: "ses_abc123",
    total_score: 82,
    risk_level: "high" as const,
    generated_at: "2024-01-15T10:30:00Z",
  },
  recommendations: [
    {
      id: "rec_001",
      assessment_id: "asmnt_001",
      title: "Consult Specialist",
      description: "Schedule appointment with a specialist.",
      priority: "high" as const,
    },
  ],
  deterministic_assessment: { risk_level: "high", score: 82 },
  ai_assessment: {
    available: true,
    ai_summary: "This screening indicates elevated risk.",
    ai_confidence: 0.92,
    ai_reasoning: "Multiple risk factors present.",
    ai_observations: [],
    ai_provider: "openai",
    ai_model: "gpt-4",
    prompt_version: "v1",
    generated_at: "2024-01-15T10:30:00Z",
  },
  insights: {
    summary: "Key health patterns identified.",
    key_findings: ["Elevated cardiovascular markers"],
    risk_factors: ["Sedentary lifestyle"],
    protective_factors: ["Non-smoker"],
    lifestyle_insights: ["Poor sleep quality"],
    follow_up_suggestions: ["GP appointment within 2 weeks"],
  },
  ai_enhanced: true,
};

const mockReturn = (overrides = {}) =>
  mockUseResults.mockReturnValue({
    result: undefined,
    isLoading: false,
    isError: false,
    error: null,
    refetch: jest.fn(),
    isFromCache: false,
    ...overrides,
  });

describe("ResultsShell", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe("Missing session", () => {
    it("shows missing session state when sessionId is null", () => {
      render(<ResultsShell sessionId={null} />);
      expect(screen.getByText("Screening Result Not Found")).toBeInTheDocument();
    });

    it("does not call the hook when session is null", () => {
      render(<ResultsShell sessionId={null} />);
      expect(mockUseResults).not.toHaveBeenCalled();
    });
  });

  describe("Loading state", () => {
    it("shows loading skeleton while fetching", () => {
      mockReturn({ isLoading: true });
      render(<ResultsShell sessionId="ses_abc123" />);
      expect(
        screen.getByRole("status", { name: /Loading your screening results/i })
      ).toBeInTheDocument();
    });
  });

  describe("Error states", () => {
    it("shows API error state on network failure", () => {
      mockReturn({ isError: true, error: new Error("Network error") });
      render(<ResultsShell sessionId="ses_abc123" />);
      expect(screen.getByText("Unable to Load Results")).toBeInTheDocument();
    });

    it("shows not found state on 404", () => {
      mockReturn({ isError: true, error: new Error("404 not found") });
      render(<ResultsShell sessionId="ses_abc123" />);
      expect(screen.getByText("Result Not Available")).toBeInTheDocument();
    });
  });

  describe("Success state", () => {
    beforeEach(() => {
      mockReturn({ result: successResult, isFromCache: true });
    });

    it("displays the backend risk level via formatRiskLevel", () => {
      render(<ResultsShell sessionId="ses_abc123" />);
      expect(screen.getByText("High Risk")).toBeInTheDocument();
    });

    it("displays the backend score", () => {
      render(<ResultsShell sessionId="ses_abc123" />);
      expect(screen.getByText("82")).toBeInTheDocument();
    });

    it("displays key findings from insights", () => {
      render(<ResultsShell sessionId="ses_abc123" />);
      expect(
        screen.getByText("Elevated cardiovascular markers")
      ).toBeInTheDocument();
    });

    it("displays recommendation title and description", () => {
      render(<ResultsShell sessionId="ses_abc123" />);
      expect(screen.getByText("Consult Specialist")).toBeInTheDocument();
      expect(
        screen.getByText("Schedule appointment with a specialist.")
      ).toBeInTheDocument();
    });

    it("displays the safety notice", () => {
      render(<ResultsShell sessionId="ses_abc123" />);
      expect(
        screen.getByText(/does not constitute a medical diagnosis/i)
      ).toBeInTheDocument();
    });

    it("provides Start New Screening navigation", () => {
      render(<ResultsShell sessionId="ses_abc123" />);
      expect(
        screen.getByRole("link", { name: /Start New Screening/i })
      ).toBeInTheDocument();
    });
  });

  describe("AI unavailable — no cascade failure", () => {
    it("still renders results when AI is unavailable", () => {
      mockReturn({
        result: {
          ...successResult,
          ai_assessment: {
            available: false,
            ai_summary: "",
            ai_confidence: 0,
            ai_reasoning: "",
            ai_observations: [],
            ai_provider: "none",
            ai_model: "none",
            prompt_version: "none",
            generated_at: null,
          },
          insights: {
            summary: "Deterministic result only.",
            key_findings: [],
            risk_factors: [],
            protective_factors: [],
            lifestyle_insights: [],
            follow_up_suggestions: [],
          },
          ai_enhanced: false,
        },
      });

      render(<ResultsShell sessionId="ses_abc123" />);

      expect(screen.getByText("High Risk")).toBeInTheDocument();
      expect(
        screen.getByText(/AI insights are currently unavailable/i)
      ).toBeInTheDocument();
      expect(
        screen.getByText(/does not constitute a medical diagnosis/i)
      ).toBeInTheDocument();
    });
  });
});
