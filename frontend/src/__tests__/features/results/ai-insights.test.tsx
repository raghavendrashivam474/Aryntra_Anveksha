/**
 * ai-insights.test.tsx
 *
 * Tests for the AIInsights component.
 * Uses AIHealthInsights type from @/types:
 *   key_findings: string[]   (not ScreeningInsight objects)
 *   risk_factors: string[]
 *   protective_factors: string[]
 *   lifestyle_insights: string[]
 *   follow_up_suggestions: string[]
 *
 * Uses AIAssessment type from @/types:
 *   available: boolean
 *   ai_summary: string       (not summary)
 *   ai_confidence: number    (not confidence)
 */
import React from "react";
import { render, screen } from "@testing-library/react";
import { AIInsights } from "@/features/results/components/ai-insights";
import type { AIAssessment, AIHealthInsights } from "@/types";

const availableAI: AIAssessment = {
  available: true,
  ai_summary: "AI summary text.",
  ai_confidence: 0.87,
  ai_reasoning: "Reasoning text.",
  ai_observations: [],
  ai_provider: "openai",
  ai_model: "gpt-4",
  prompt_version: "v1",
  generated_at: null,
};

const unavailableAI: AIAssessment = {
  available: false,
  ai_summary: "",
  ai_confidence: 0,
  ai_reasoning: "",
  ai_observations: [],
  ai_provider: "none",
  ai_model: "none",
  prompt_version: "none",
  generated_at: null,
};

const populatedInsights: AIHealthInsights = {
  summary: "Overall summary text.",
  key_findings: ["Irregular sleep detected.", "Elevated stress markers."],
  risk_factors: ["Sedentary lifestyle"],
  protective_factors: ["Non-smoker"],
  lifestyle_insights: ["Poor sleep hygiene"],
  follow_up_suggestions: ["Consult GP"],
};

const emptyInsights: AIHealthInsights = {
  summary: "No insights available.",
  key_findings: [],
  risk_factors: [],
  protective_factors: [],
  lifestyle_insights: [],
  follow_up_suggestions: [],
};

describe("AIInsights", () => {
  describe("AI available with insights", () => {
    it("renders key findings from the backend", () => {
      render(
        <AIInsights
          insights={populatedInsights}
          aiAssessment={availableAI}
          aiEnhanced={true}
        />
      );
      expect(
        screen.getByText("Irregular sleep detected.")
      ).toBeInTheDocument();
      expect(
        screen.getByText("Elevated stress markers.")
      ).toBeInTheDocument();
    });

    it("renders risk factors", () => {
      render(
        <AIInsights
          insights={populatedInsights}
          aiAssessment={availableAI}
          aiEnhanced={true}
        />
      );
      expect(screen.getByText("Sedentary lifestyle")).toBeInTheDocument();
    });

    it("shows AI Powered badge when aiEnhanced is true", () => {
      render(
        <AIInsights
          insights={populatedInsights}
          aiAssessment={availableAI}
          aiEnhanced={true}
        />
      );
      expect(screen.getByText("Powered by AI")).toBeInTheDocument();
    });

    it("displays confidence percentage", () => {
      render(
        <AIInsights
          insights={populatedInsights}
          aiAssessment={availableAI}
          aiEnhanced={true}
        />
      );
      expect(screen.getByText(/87%/)).toBeInTheDocument();
    });
  });

  describe("AI unavailable", () => {
    it("shows unavailable notice instead of error page", () => {
      render(
        <AIInsights
          insights={emptyInsights}
          aiAssessment={unavailableAI}
          aiEnhanced={false}
        />
      );
      expect(
        screen.getByText(/AI insights are currently unavailable/i)
      ).toBeInTheDocument();
    });

    it("still renders the section — does not collapse", () => {
      render(
        <AIInsights
          insights={emptyInsights}
          aiAssessment={unavailableAI}
          aiEnhanced={false}
        />
      );
      expect(screen.getByText("AI Health Insights")).toBeInTheDocument();
    });
  });

  describe("AI available but no insights", () => {
    it("shows empty state message", () => {
      render(
        <AIInsights
          insights={emptyInsights}
          aiAssessment={availableAI}
          aiEnhanced={true}
        />
      );
      expect(
        screen.getByText(/No specific insights were identified/i)
      ).toBeInTheDocument();
    });
  });
});
