"use client";

import React from "react";
import { ShieldCheck } from "lucide-react";
import { Card } from "@/components/ui/card";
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
    <Card className="p-6 border-border/80 shadow-sm">
      <div className="flex items-center gap-2 mb-3 text-primary">
        <ShieldCheck className="w-5 h-5" />
        <h2 className="text-h4 font-bold text-foreground">Clinical Summary</h2>
      </div>
      <p className="text-body text-muted-foreground leading-relaxed">
        {summary}
      </p>
      <div className="mt-4 pt-3 border-t border-border/60 flex items-center gap-2 text-caption text-muted-foreground">
        <span className={`w-2 h-2 rounded-full ${aiEnhanced ? "bg-primary" : "bg-brand-green"}`} />
        <span>
          {aiEnhanced ? "Generated via AI health reasoning model" : "Derived from deterministic clinical rules"}
        </span>
      </div>
    </Card>
  );
}