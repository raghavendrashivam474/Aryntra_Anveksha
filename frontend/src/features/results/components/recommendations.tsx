/**
 * recommendations.tsx
 * Renders backend-generated recommendations.
 * Uses rec.title + rec.description - NOT a text field.
 */
import React from "react";
import { Card, CardContent } from "@/components/ui";
import { formatPriority } from "@/lib/utils";
import type { Recommendation } from "@/types";

interface RecommendationsProps {
  recommendations: Recommendation[];
}

function RecommendationItem({ rec }: { rec: Recommendation }) {
  const priorityColor = {
    high:   "bg-danger-muted text-red-700",
    medium: "bg-warning-muted text-amber-700",
    low:    "bg-success-muted text-emerald-700",
  }[rec.priority] ?? "bg-muted text-muted-foreground";

  return (
    <li className="rounded-lg border border-border bg-surface p-4">
      <div className="flex items-start justify-between gap-3 mb-2">
        <h3 className="text-label font-semibold text-foreground">{rec.title}</h3>
        <span className={`shrink-0 rounded-full px-2 py-0.5 text-caption font-medium ${priorityColor}`}>
          {formatPriority(rec.priority)}
        </span>
      </div>
      <p className="text-body-sm text-muted-foreground leading-relaxed">{rec.description}</p>
    </li>
  );
}

export function Recommendations({ recommendations }: RecommendationsProps) {
  if (recommendations.length === 0) return null;
  return (
    <Card>
      <CardContent className="p-6">
        <h2 id="recommendations-heading" className="text-h4 font-semibold text-foreground mb-5">
          Recommendations
        </h2>
        <ul className="space-y-3" aria-labelledby="recommendations-heading">
          {recommendations.map((rec) => (
            <RecommendationItem key={rec.id} rec={rec} />
          ))}
        </ul>
      </CardContent>
    </Card>
  );
}