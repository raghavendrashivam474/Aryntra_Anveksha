"use client";

import React from "react";
import { Brain, Sparkles, AlertCircle, CheckCircle2, Info, LucideIcon } from "lucide-react";
import { Card } from "@/components/ui/card";
import type { AIAssessment, AIHealthInsights } from "@/types";

interface AIInsightsProps {
  insights: AIHealthInsights;
  aiAssessment: AIAssessment;
  aiEnhanced?: boolean;
}

function InsightBlock({ title, items, icon: Icon, colorClass }: { title: string; items: string[]; icon: LucideIcon; colorClass: string }) {
  if (!items || items.length === 0) return null;
  return (
    <div className="p-4 rounded-xl bg-muted/30 border border-border/60 space-y-2">
      <div className="flex items-center gap-2 font-semibold text-body-sm text-foreground">
        <Icon className={`w-4 h-4 ${colorClass}`} />
        <h3>{title}</h3>
      </div>
      <ul className="space-y-1.5 pl-6 list-disc text-body-sm text-muted-foreground" role="list">
        {items.map((item, idx) => (
          <li key={idx} className="leading-relaxed">{item}</li>
        ))}
      </ul>
    </div>
  );
}

export function AIInsights({ insights, aiAssessment, aiEnhanced = true }: AIInsightsProps) {
  const isAvailable = aiAssessment.available;
  const hasContent =
    (insights.key_findings && insights.key_findings.length > 0) ||
    (insights.risk_factors && insights.risk_factors.length > 0) ||
    (insights.protective_factors && insights.protective_factors.length > 0) ||
    (insights.lifestyle_insights && insights.lifestyle_insights.length > 0) ||
    (insights.follow_up_suggestions && insights.follow_up_suggestions.length > 0);

  return (
    <Card className="p-6 border-border/80 shadow-sm space-y-6">
      <div className="flex items-center justify-between border-b border-border/60 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="p-2 bg-primary/10 text-primary rounded-lg">
            <Brain className="w-5 h-5" />
          </div>
          <div>
            <h2 id="ai-insights-heading" className="text-h4 font-bold text-foreground">AI Health Insights</h2>
            <p className="text-caption text-muted-foreground">Contextual explanation based on your responses</p>
          </div>
        </div>
        {aiEnhanced && isAvailable && (
          <span className="text-caption font-semibold text-primary bg-primary/10 px-3 py-1 rounded-full flex items-center gap-1">
            <Sparkles className="w-3.5 h-3.5" /> Powered by AI
          </span>
        )}
      </div>

      {!isAvailable ? (
        <div className="p-4 rounded-xl bg-muted/40 border border-border text-center space-y-1" role="status">
          <p className="text-body-sm font-medium text-foreground">
            AI insights are currently unavailable
          </p>
          <p className="text-caption text-muted-foreground">
            Your assessment is complete and based on the deterministic screening engine.
            AI-enhanced insights are available immediately after completing a screening in the same session.
          </p>
        </div>
      ) : !hasContent ? (
        <p className="text-body-sm text-muted-foreground">
          No specific insights were identified for this screening.
        </p>
      ) : (
        <div className="space-y-4">
          <InsightBlock title="Key Findings" items={insights.key_findings} icon={Info} colorClass="text-primary" />
          <InsightBlock title="Risk Factors" items={insights.risk_factors} icon={AlertCircle} colorClass="text-danger" />
          <InsightBlock title="Protective Factors" items={insights.protective_factors} icon={CheckCircle2} colorClass="text-brand-green" />
          <InsightBlock title="Lifestyle Insights" items={insights.lifestyle_insights} icon={Sparkles} colorClass="text-primary" />
          <InsightBlock title="Follow-up Suggestions" items={insights.follow_up_suggestions} icon={Info} colorClass="text-primary" />

          {aiAssessment.ai_confidence > 0 && (
            <div className="text-caption text-muted-foreground text-right pt-2">
              AI assessment confidence: {(aiAssessment.ai_confidence * 100).toFixed(0)}%
              {aiAssessment.ai_provider && aiAssessment.ai_provider !== "none" && ` - ${aiAssessment.ai_provider}`}
            </div>
          )}
        </div>
      )}
    </Card>
  );
}