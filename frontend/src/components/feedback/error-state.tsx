/**
 * error-state.tsx
 *
 * Error state components.
 *
 * ErrorState    - inline error within a section
 * PageError     - full page error with retry
 */
"use client";

import * as React from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui";
import { cn } from "@/lib/utils";

export interface ErrorStateProps {
  title?: string;
  message: string;
  onRetry?: () => void;
  className?: string;
}

export function ErrorState({
  title = "Something went wrong",
  message,
  onRetry,
  className,
}: ErrorStateProps) {
  return (
    <div
      role="alert"
      className={cn(
        "flex flex-col items-center gap-3 rounded-xl border border-danger-muted",
        "bg-danger-muted/50 p-6 text-center",
        className
      )}
    >
      <AlertTriangle
        className="h-8 w-8 text-danger"
        aria-hidden="true"
      />
      <div>
        <p className="text-label font-semibold text-foreground">{title}</p>
        <p className="text-body-sm text-muted-foreground mt-1">{message}</p>
      </div>
      {onRetry && (
        <Button
          variant="outline"
          size="sm"
          onClick={onRetry}
          className="gap-2"
        >
          <RefreshCw className="h-4 w-4" aria-hidden="true" />
          Try Again
        </Button>
      )}
    </div>
  );
}

export function PageError({
  title = "Unable to load this page",
  message,
  onRetry,
}: ErrorStateProps) {
  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center p-8">
      <ErrorState
        title={title}
        message={message}
        onRetry={onRetry}
        className="max-w-md w-full"
      />
    </div>
  );
}
