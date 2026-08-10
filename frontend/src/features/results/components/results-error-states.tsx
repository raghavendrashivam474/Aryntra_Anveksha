/**
 * results-error-states.tsx
 * Error and empty states for the results page.
 * Plain HTML only - no Radix Slot, no Button asChild, no next/link.
 */
import React from "react";

const primaryLinkClass =
  "inline-flex items-center justify-center rounded-lg bg-primary px-6 py-3 " +
  "text-sm font-semibold text-primary-foreground shadow-sm " +
  "hover:bg-primary-hover focus:outline-none focus:ring-2 " +
  "focus:ring-ring focus:ring-offset-2 transition-colors";

const outlineLinkClass =
  "inline-flex items-center justify-center rounded-lg border border-border " +
  "bg-background px-6 py-3 text-sm font-medium text-foreground " +
  "hover:bg-muted focus:outline-none focus:ring-2 " +
  "focus:ring-ring focus:ring-offset-2 transition-colors";

function ResultsErrorLayout({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children?: React.ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center py-16 px-4 text-center" role="alert">
      <div className="space-y-2 mb-6">
        <h2 className="text-h3 font-semibold text-foreground">{title}</h2>
        <p className="text-body-sm text-muted-foreground max-w-sm mx-auto">{description}</p>
      </div>
      {children && (
        <div className="flex flex-col items-center gap-3 sm:flex-row">{children}</div>
      )}
    </div>
  );
}

export function MissingSessionState() {
  return (
    <ResultsErrorLayout
      title="Screening Result Not Found"
      description="We couldn't determine which screening you want to view. Please complete a screening to see your results."
    >
      <a href="/screening" className={primaryLinkClass}>Start New Screening</a>
    </ResultsErrorLayout>
  );
}

export function ResultNotFoundState({ sessionId }: { sessionId: string }) {
  return (
    <ResultsErrorLayout
      title="Result Not Available"
      description="The screening result could not be found. The screening may still be processing, or the session may have expired."
    >
      <span className="font-mono text-caption text-muted-foreground">Session: {sessionId}</span>
      <a href="/screening" className={primaryLinkClass}>Start New Screening</a>
    </ResultsErrorLayout>
  );
}

export function ResultsAPIErrorState({ onRetry }: { onRetry: () => void }) {
  return (
    <ResultsErrorLayout
      title="Unable to Load Results"
      description="We encountered an issue retrieving your screening results. Please try again."
    >
      <button type="button" onClick={onRetry} className={primaryLinkClass}>Try Again</button>
      <a href="/screening" className={outlineLinkClass}>Start New Screening</a>
    </ResultsErrorLayout>
  );
}