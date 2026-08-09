/**
 * stat-card.tsx
 *
 * Dashboard statistic card.
 * Displays a label, a primary value, and an optional change indicator.
 * Used on the dashboard overview for KPIs like total patients,
 * completion rate, high risk percentage, etc.
 */
import * as React from "react";
import { cn } from "@/lib/utils";
import { Card, CardContent } from "./card";

export interface StatCardProps {
  /** Card title / metric label */
  label: string;
  /** Primary value displayed large */
  value: string | number;
  /** Supporting description */
  description?: string;
  /** Icon component to display */
  icon?: React.ReactNode;
  /** Semantic emphasis variant */
  variant?: "default" | "success" | "warning" | "danger" | "info";
  className?: string;
}

const variantStyles: Record<NonNullable<StatCardProps["variant"]>, string> = {
  default: "border-border",
  success: "border-l-4 border-l-success",
  warning: "border-l-4 border-l-warning",
  danger:  "border-l-4 border-l-danger",
  info:    "border-l-4 border-l-info",
};

export function StatCard({
  label,
  value,
  description,
  icon,
  variant = "default",
  className,
}: StatCardProps) {
  return (
    <Card className={cn(variantStyles[variant], className)}>
      <CardContent className="p-5">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <p className="text-caption text-muted-foreground uppercase tracking-wide font-medium truncate">
              {label}
            </p>
            <p className="text-display mt-1 font-bold text-foreground leading-none">
              {value}
            </p>
            {description && (
              <p className="text-caption text-muted-foreground mt-1">
                {description}
              </p>
            )}
          </div>
          {icon && (
            <div className="shrink-0 text-muted-foreground mt-0.5">
              {icon}
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
