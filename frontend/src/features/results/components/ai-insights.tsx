/**
 * ai-insights.tsx
 * Renders structured AI health insights from the backend.
 * insights fields are string arrays - not objects with title/content.
 * Uses plain HTML only - no Alert component dependency.
 */
import React from "react";
import { Card, CardContent } from "@/components/ui";
import type { AIAssessment, AIHealthInsights } from "@/types";

interface AIInsightsProps {
  insights: AIHealthInsights;
  aiAssessment: AIAssessment;
  aiEnhanced: boolean;
}

function InsightSection({ label, items }: { label: string; items: string[] }) {
  if (items.length === 0) return null;
  return (
    <div>
      <h3 className="text-label font-semibold text-foreground mb-2">{label}</h3>
      <ul className="space-y-1.5" role="list">
        {items.map((item, index) => (
          <li key={index} className="flex items-start gap-2 text-body-sm text-muted-foreground">
            <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-info" aria-hidden="true" />
            {item}
          </li>
        ))}
      </ul>
    </div>
  );
}

function AIUnavailableNotice() {
  return (
    <div className="rounded-lg border border-border bg-muted/30 p-4" role="status">
      <p className="font-medium text-foreground text-body-sm">
        AI insights are currently unavailable
      </p>
      <p className="mt-1 text-body-sm text-muted-foreground">
        Your assessment is complete and based on the deterministic screening engine.
        AI-enhanced insights are available immediately after completing a screening
        in the same session.
      </p>
    </div>
  );
}

export function AIInsights({ insights, aiAssessment, aiEnhanced }: AIInsightsProps) {
  const hasContent =
    insights.key_findings.length > 0 ||
    insights.risk_factors.length > 0 ||
    insights.protective_factors.length > 0 ||
    insights.lifestyle_insights.length > 0 ||
    insights.follow_up_suggestions.length > 0;

  return (
    <Card>
      <CardContent className="p-6">
        <div className="mb-5 flex items-center justify-between">
          <h2 id="ai-insights-heading" className="text-h4 font-semibold text-foreground">
            AI Health Insights
          </h2>
          {aiEnhanced && aiAssessment.available && (
            <span className="rounded-full bg-info-muted px-3 py-1 text-caption font-medium text-sky-700">
              Powered by AI
            </span>
          )}
        </div>

        {!aiAssessment.available && <AIUnavailableNotice />}

        {aiAssessment.available && (
          <>
            {!hasContent ? (
              <p className="text-body-sm text-muted-foreground">
                No specific insights were identified for this screening.
              </p>
            ) : (
              <div className="space-y-5">
                <InsightSection label="Key Findings" items={insights.key_findings} />
                <InsightSection label="Risk Factors" items={insights.risk_factors} />
                <InsightSection label="Protective Factors" items={insights.protective_factors} />
                <InsightSection label="Lifestyle Insights" items={insights.lifestyle_insights} />
                <InsightSection label="Follow-up Suggestions" items={insights.follow_up_suggestions} />
              </div>
            )}
            {aiAssessment.ai_confidence > 0 && (
              <p className="mt-4 text-caption text-muted-foreground">
                AI assessment confidence: {Math.round(aiAssessment.ai_confidence * 100)}%
                {aiAssessment.ai_provider !== "none" && ` - ${aiAssessment.ai_provider}`}
              </p>
            )}
          </>
        )}
      </CardContent>
    </Card>
  );
}