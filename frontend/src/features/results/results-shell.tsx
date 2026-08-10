/**
 * results-shell.tsx
 * useScreeningResult now returns a normalised CompleteScreeningResponse
 * regardless of source. Shell just passes fields to components.
 */
"use client";

import React from "react";
import { useScreeningResult } from "./hooks/use-results";
import {
  RiskCard,
  AssessmentSummary,
  AIInsights,
  Recommendations,
  SafetyNotice,
  ResultMetadata,
  ResultsLoadingSkeleton,
  MissingSessionState,
  ResultNotFoundState,
  ResultsAPIErrorState,
} from "./components";

interface ResultsShellProps {
  sessionId: string | null;
}

function ResultsActionBar() {
  return (
    <div className="flex flex-col gap-3 pt-2 sm:flex-row sm:justify-between">
      <a
        href="/screening"
        className="inline-flex items-center justify-center rounded-lg bg-primary px-6 py-3 text-sm font-semibold text-primary-foreground shadow-sm hover:bg-primary-hover focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 transition-colors text-center"
      >
        Start New Screening
      </a>
    </div>
  );
}

export function ResultsShell({ sessionId }: ResultsShellProps) {
  if (!sessionId) {
    return (
      <div className="py-16">
        <MissingSessionState />
      </div>
    );
  }
  return <ResultsShellInner sessionId={sessionId} />;
}

function ResultsShellInner({ sessionId }: { sessionId: string }) {
  const { result, isLoading, isError, error, refetch } = useScreeningResult({
    sessionId,
  });

  if (isLoading) {
    return (
      <div className="mx-auto max-w-2xl">
        <ResultsLoadingSkeleton />
      </div>
    );
  }

  if (isError) {
    const is404 =
      (error?.message ?? "").includes("404") ||
      (error?.message ?? "").toLowerCase().includes("not found");

    if (is404) {
      return (
        <div className="py-16">
          <ResultNotFoundState sessionId={sessionId} />
        </div>
      );
    }
    return (
      <div className="py-16">
        <ResultsAPIErrorState onRetry={refetch} />
      </div>
    );
  }

  if (!result) {
    return (
      <div className="py-16">
        <ResultNotFoundState sessionId={sessionId} />
      </div>
    );
  }

  return (
    <main
      className="mx-auto max-w-2xl space-y-6"
      aria-label="Screening results"
    >
      <ResultMetadata session={result.session} />
      <RiskCard
        deterministicAssessment={result.deterministic_assessment}
        aiEnhanced={result.ai_enhanced}
      />
      <AssessmentSummary
        aiAssessment={result.ai_assessment}
        insights={result.insights}
        aiEnhanced={result.ai_enhanced}
      />
      <AIInsights
        insights={result.insights}
        aiAssessment={result.ai_assessment}
        aiEnhanced={result.ai_enhanced}
      />
      <Recommendations recommendations={result.recommendations} />
      <SafetyNotice />
      <ResultsActionBar />
    </main>
  );
}