"use client";

import React from "react";
import { Sparkles } from "lucide-react";
import { Card } from "@/components/ui/card";
import { formatPriority } from "@/lib/utils";
import type { Recommendation } from "@/types";

interface RecommendationsProps {
  recommendations: Recommendation[];
}

export function Recommendations({ recommendations }: RecommendationsProps) {
  if (!recommendations || recommendations.length === 0) return null;

  return (
    <Card className="p-6 border-border/80 shadow-sm space-y-6">
      <div className="flex items-center gap-2.5 border-b border-border/60 pb-4">
        <div className="p-2 bg-brand-green/10 text-brand-green rounded-lg">
          <Sparkles className="w-5 h-5" />
        </div>
        <div>
          <h2 id="recommendations-heading" className="text-h4 font-bold text-foreground">
            Recommended Next Steps
          </h2>
          <p className="text-caption text-muted-foreground">Actionable guidance tailored to your assessment</p>
        </div>
      </div>

      <ul className="space-y-3" role="list" aria-labelledby="recommendations-heading">
        {recommendations.map((rec, idx) => {
          const priorityStyles = {
            high: "border-l-4 border-l-danger bg-danger/5",
            medium: "border-l-4 border-l-warning bg-warning/5",
            low: "border-l-4 border-l-brand-green bg-brand-green/5",
          }[rec.priority] ?? "border-l-4 border-l-primary bg-muted/20";

          return (
            <li key={rec.id} className={`p-4 rounded-r-xl border border-border/60 ${priorityStyles} space-y-1`}>
              <div className="flex items-center justify-between">
                <span className="text-caption font-bold text-muted-foreground">
                  0{idx + 1}
                </span>
                <span className="text-overline font-semibold uppercase px-2 py-0.5 rounded bg-white/80 text-foreground border border-border/60">
                  {formatPriority(rec.priority)}
                </span>
              </div>
              <h3 className="text-body-sm font-bold text-foreground">{rec.title}</h3>
              <p className="text-caption text-muted-foreground leading-relaxed">{rec.description}</p>
            </li>
          );
        })}
      </ul>
    </Card>
  );
}