/**
 * loading.tsx
 *
 * Loading state components.
 *
 * Spinner        - inline spinner
 * Skeleton       - placeholder block for content loading
 * PageLoading    - full page loading overlay
 * SectionLoading - loading state for a card/section
 */
import * as React from "react";
import { cn } from "@/lib/utils";

// ---------------------------------------------------------------------------
// Spinner
// ---------------------------------------------------------------------------
export function Spinner({ className }: { className?: string }) {
  return (
    <div
      role="status"
      aria-label="Loading"
      className={cn(
        "h-5 w-5 animate-spin rounded-full",
        "border-2 border-muted border-t-primary",
        className
      )}
    />
  );
}

// ---------------------------------------------------------------------------
// Skeleton
// ---------------------------------------------------------------------------
export function Skeleton({ className }: { className?: string }) {
  return (
    <div
      aria-hidden="true"
      className={cn(
        "animate-pulse rounded-md bg-muted",
        className
      )}
    />
  );
}

// ---------------------------------------------------------------------------
// Page Loading
// ---------------------------------------------------------------------------
export function PageLoading({ message = "Loading..." }: { message?: string }) {
  return (
    <div
      role="status"
      aria-live="polite"
      className="flex min-h-[60vh] flex-col items-center justify-center gap-4"
    >
      <Spinner className="h-10 w-10" />
      <p className="text-body text-muted-foreground">{message}</p>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Section Loading (for cards / panels)
// ---------------------------------------------------------------------------
export function SectionLoading({ rows = 3 }: { rows?: number }) {
  return (
    <div role="status" aria-label="Loading content" className="space-y-3 p-4">
      {Array.from({ length: rows }).map((_, i) => (
        <Skeleton
          key={i}
          className={cn("h-4", i === 0 ? "w-3/4" : i % 2 === 0 ? "w-full" : "w-5/6")}
        />
      ))}
    </div>
  );
}

// M9.2 addition — named export used by Questionnaire
export function LoadingSpinner({ size = "md" }: { size?: "sm" | "md" | "lg" }) {
  const dim = size === "lg" ? "h-10 w-10" : size === "sm" ? "h-4 w-4" : "h-6 w-6";
  return (
    <div
      aria-label="Loading"
      role="status"
      className={`${dim} rounded-full border-4 border-blue-200 border-t-blue-600 animate-spin`}
    />
  );
}
