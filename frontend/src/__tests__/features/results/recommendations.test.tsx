/**
 * recommendations.test.tsx
 *
 * Tests for the Recommendations component.
 * Uses Recommendation type from @/types:
 *   id: string
 *   assessment_id: string
 *   title: string        — headline (NOT text)
 *   description: string  — full advice (NOT text)
 *   priority: RecommendationPriority
 */
import React from "react";
import { render, screen } from "@testing-library/react";
import { Recommendations } from "@/features/results/components/recommendations";
import type { Recommendation } from "@/types";

const sampleRecs: Recommendation[] = [
  {
    id: "rec_001",
    assessment_id: "asmnt_001",
    title: "Schedule GP Appointment",
    description: "Consult with your GP within 2 weeks.",
    priority: "high",
  },
  {
    id: "rec_002",
    assessment_id: "asmnt_001",
    title: "Sleep Assessment",
    description: "Consider a sleep quality assessment.",
    priority: "medium",
  },
  {
    id: "rec_003",
    assessment_id: "asmnt_001",
    title: "Stress Management",
    description: "Track stress levels with a wellness journal.",
    priority: "low",
  },
];

describe("Recommendations", () => {
  it("renders backend-provided recommendation titles", () => {
    render(<Recommendations recommendations={sampleRecs} />);
    expect(screen.getByText("Schedule GP Appointment")).toBeInTheDocument();
    expect(screen.getByText("Sleep Assessment")).toBeInTheDocument();
  });

  it("renders backend-provided recommendation descriptions", () => {
    render(<Recommendations recommendations={sampleRecs} />);
    expect(
      screen.getByText("Consult with your GP within 2 weeks.")
    ).toBeInTheDocument();
  });

  it("renders all provided recommendations", () => {
    render(<Recommendations recommendations={sampleRecs} />);
    const items = screen.getAllByRole("listitem");
    expect(items).toHaveLength(3);
  });

  it("renders nothing when recommendations array is empty", () => {
    const { container } = render(<Recommendations recommendations={[]} />);
    expect(container.firstChild).toBeNull();
  });

  it("shows priority labels", () => {
    render(<Recommendations recommendations={sampleRecs} />);
    expect(screen.getByText("High Priority")).toBeInTheDocument();
    expect(screen.getByText("Medium Priority")).toBeInTheDocument();
    expect(screen.getByText("Low Priority")).toBeInTheDocument();
  });
});
