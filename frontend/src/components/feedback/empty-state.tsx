/**
 * empty-state.tsx
 *
 * Empty state component.
 * Displayed when a list or section has no data to show.
 */
import * as React from "react";
import { cn } from "@/lib/utils";

export interface EmptyStateProps {
  icon?: React.ReactNode;
  title: string;
  description?: string;
  action?: React.ReactNode;
  className?: string;
}

export function EmptyState({
  icon,
  title,
  description,
  action,
  className,
}: EmptyStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center gap-3",
        "rounded-xl border border-dashed border-border",
        "bg-muted/30 p-10 text-center",
        className
      )}
    >
      {icon && (
        <div className="text-muted-foreground/60" aria-hidden="true">
          {icon}
        </div>
      )}
      <div>
        <p className="text-label font-semibold text-foreground">{title}</p>
        {description && (
          <p className="text-body-sm text-muted-foreground mt-1">
            {description}
          </p>
        )}
      </div>
      {action && <div className="mt-2">{action}</div>}
    </div>
  );
}
