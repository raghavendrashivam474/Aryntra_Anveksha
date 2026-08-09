/**
 * page-header.tsx
 *
 * Consistent page title, description, and action area
 * used at the top of every feature page.
 */
import * as React from "react";
import { cn } from "@/lib/utils";
import { Separator } from "@/components/ui";

export interface PageHeaderProps {
  title: string;
  description?: string;
  /** Right-aligned action buttons */
  actions?: React.ReactNode;
  className?: string;
}

export function PageHeader({ title, description, actions, className }: PageHeaderProps) {
  return (
    <div className={cn("mb-6", className)}>
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <h1 className="text-h2 font-bold text-foreground">{title}</h1>
          {description && (
            <p className="text-body-sm text-muted-foreground mt-1">
              {description}
            </p>
          )}
        </div>
        {actions && (
          <div className="flex items-center gap-2 shrink-0">
            {actions}
          </div>
        )}
      </div>
      <Separator className="mt-4" />
    </div>
  );
}
