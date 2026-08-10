/**
 * risk-card.tsx
 * Displays the overall risk level and score from the backend.
 * risk_level and score come from DeterministicAssessment - displayed, not computed.
 */
import React from "react";
import { Card, CardContent, Badge } from "@/components/ui";
import { formatRiskLevel, getRiskLevelVariant } from "@/lib/utils";
import type { DeterministicAssessment } from "@/types";

interface RiskCardProps {
  deterministicAssessment: DeterministicAssessment;
  aiEnhanced: boolean;
}

export function RiskCard({ deterministicAssessment, aiEnhanced }: RiskCardProps) {
  const { risk_level, score } = deterministicAssessment;
  const displayLabel = formatRiskLevel(risk_level as "low" | "medium" | "high");
  const variant = getRiskLevelVariant(risk_level as "low" | "medium" | "high");
  const scoreRounded = Math.round(score);

  const variantStyles = {
    success: { border: "border-success", bg: "bg-success-muted", bar: "bg-success", text: "text-emerald-700" },
    warning: { border: "border-warning", bg: "bg-warning-muted", bar: "bg-warning", text: "text-amber-700" },
    danger:  { border: "border-danger",  bg: "bg-danger-muted",  bar: "bg-danger",  text: "text-red-700" },
    default: { border: "border-border",  bg: "bg-muted",         bar: "bg-muted-foreground", text: "text-foreground" },
  } as const;

  const styles = variantStyles[variant] ?? variantStyles.default;

  return (
    <Card className={`border-2 ${styles.border} ${styles.bg}`} role="region" aria-label="Overall Risk Assessment">
      <CardContent className="p-8">
        <div className="mb-6 flex items-center justify-between">
          <span className="text-caption font-medium tracking-widest text-muted-foreground uppercase">
            Overall Risk
          </span>
          {aiEnhanced && (
            <Badge variant="info" aria-label="AI enhanced assessment">
              AI Enhanced
            </Badge>
          )}
        </div>

        <p
          className={`mb-3 text-center text-5xl font-bold tracking-tight ${styles.text}`}
          aria-label={`Risk level: ${displayLabel}`}
        >
          {displayLabel}
        </p>

        <p
          className="mb-6 text-center text-2xl font-semibold text-foreground"
          aria-label={`Risk score: ${scoreRounded} out of 100`}
        >
          {scoreRounded}
          <span className="text-lg font-normal text-muted-foreground"> / 100</span>
        </p>

        <div
          className="h-3 w-full overflow-hidden rounded-full bg-background/60"
          role="progressbar"
          aria-valuenow={scoreRounded}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label={`Risk score: ${scoreRounded} percent`}
        >
          <div
            className={`h-full rounded-full transition-all duration-700 ${styles.bar}`}
            style={{ width: `${Math.min(Math.max(scoreRounded, 0), 100)}%` }}
          />
        </div>
      </CardContent>
    </Card>
  );
}