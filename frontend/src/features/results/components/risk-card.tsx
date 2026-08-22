"use client";

import React from "react";
import { Shield, Sparkles } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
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

  const styleMap = {
    success: {
      border: "border-brand-green/40",
      bg: "bg-brand-green/5",
      badgeBg: "bg-brand-green/20 text-emerald-800",
      progress: "bg-brand-green",
      text: "text-emerald-700",
    },
    warning: {
      border: "border-warning/40",
      bg: "bg-warning/5",
      badgeBg: "bg-warning/20 text-amber-800",
      progress: "bg-warning",
      text: "text-amber-700",
    },
    danger: {
      border: "border-danger/40",
      bg: "bg-danger/5",
      badgeBg: "bg-danger/20 text-red-800",
      progress: "bg-danger",
      text: "text-red-700",
    },
    default: {
      border: "border-border",
      bg: "bg-muted/20",
      badgeBg: "bg-muted text-muted-foreground",
      progress: "bg-primary",
      text: "text-foreground",
    },
  };

  const style = styleMap[variant] ?? styleMap.default;

  return (
    <Card 
      className={`p-6 sm:p-8 border-2 ${style.border} ${style.bg} shadow-sm relative overflow-hidden`}
      role="region"
      aria-label="Overall Risk Assessment"
    >
      <div className="flex items-center justify-between mb-6">
        <span className="text-overline font-semibold text-muted-foreground tracking-wider uppercase">
          Overall Risk Level
        </span>
        {aiEnhanced ? (
          <Badge 
            aria-label="AI enhanced assessment"
            className="bg-primary/10 text-primary border-primary/20 flex items-center gap-1 font-semibold px-2.5 py-1"
          >
            <Sparkles className="w-3.5 h-3.5 text-primary" /> AI Enhanced
          </Badge>
        ) : (
          <Badge variant="outline" className="flex items-center gap-1 font-medium">
            <Shield className="w-3.5 h-3.5 text-muted-foreground" /> Clinical Engine
          </Badge>
        )}
      </div>

      <div className="grid sm:grid-cols-2 gap-6 items-center my-2">
        <div>
          <span 
            className={`inline-block px-4 py-1.5 rounded-full font-bold text-h3 capitalize ${style.badgeBg} mb-2`}
            aria-label={`Risk level: ${displayLabel}`}
          >
            {displayLabel}
          </span>
          <p className="text-caption text-muted-foreground">
            Based on rule-based clinical algorithm and health indicators.
          </p>
        </div>

        <div className="text-left sm:text-right border-t sm:border-t-0 sm:border-l border-border/60 pt-4 sm:pt-0 sm:pl-6">
          <p className="text-overline text-muted-foreground uppercase">Assessment Score</p>
          <p 
            className="text-display font-extrabold text-foreground tracking-tight"
            aria-label={`Risk score: ${scoreRounded} out of 100`}
          >
            {scoreRounded} <span className="text-h3 font-medium text-muted-foreground">/ 100</span>
          </p>
        </div>
      </div>

      {/* Visual Risk Scale & Progress Bar */}
      <div className="mt-6 space-y-2">
        <div className="flex justify-between text-caption font-semibold text-muted-foreground">
          <span>Low (0-33)</span>
          <span>Moderate (34-66)</span>
          <span>High (67-100)</span>
        </div>
        <div 
          role="progressbar"
          aria-valuenow={scoreRounded}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label={`Risk score: ${scoreRounded} percent`}
          className="h-3 w-full bg-background rounded-full overflow-hidden p-0.5 border border-border/60 flex"
        >
          <div className="h-full bg-brand-green/30 w-1/3 rounded-l-full" />
          <div className="h-full bg-warning/30 w-1/3" />
          <div className="h-full bg-danger/30 w-1/3 rounded-r-full" />
        </div>
        <div className="relative w-full h-2">
          <div 
            className="absolute top-0 w-3 h-3 bg-foreground rounded-full -mt-0.5 shadow-md border-2 border-white transition-all duration-500"
            style={{ left: `calc(${Math.min(Math.max(scoreRounded, 0), 100)}% - 6px)` }}
          />
        </div>
      </div>
    </Card>
  );
}