/**
 * assessment-summary.tsx
 * Displays the assessment summary.
 * Content comes from the backend - not generated here.
 */
import React from "react";
import { Card, CardContent } from "@/components/ui";
import type { AIAssessment, AIHealthInsights } from "@/types";

interface AssessmentSummaryProps {
  aiAssessment: AIAssessment;
  insights: AIHealthInsights;
  aiEnhanced: boolean;
}

export function AssessmentSummary({ aiAssessment, insights, aiEnhanced }: AssessmentSummaryProps) {
  const summary =
    aiEnhanced && aiAssessment.available && aiAssessment.ai_summary
      ? aiAssessment.ai_summary
      : insights.summary;

  if (!summary) return null;

  return (
    <Card>
      <CardContent className="p-6">
        <h2 className="text-h4 font-semibold text-foreground mb-3">
          Assessment Summary
        </h2>
        <p className="text-body text-muted-foreground leading-relaxed">{summary}</p>
        <div className="mt-4 flex items-center gap-2">
          <div
            className={`h-2 w-2 rounded-full ${aiEnhanced ? "bg-info" : "bg-muted-foreground"}`}
            aria-hidden="true"
          />
          <span className="text-caption text-muted-foreground">
            {aiEnhanced ? "AI-enhanced assessment" : "Deterministic screening assessment"}
          </span>
        </div>
      </CardContent>
    </Card>
  );
}