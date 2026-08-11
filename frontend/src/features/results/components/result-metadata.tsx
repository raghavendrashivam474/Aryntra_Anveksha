/**
 * result-metadata.tsx
 * Accepts either a session object or flat props. Never dereferences undefined.
 */
import React from "react";
import { formatDate } from "@/lib/utils";
import type { ScreeningSession } from "@/types";

interface ResultMetadataProps {
  session?: ScreeningSession | null;
  sessionId?: string;
  completedAt?: string | null;
}

export function ResultMetadata({ session, sessionId, completedAt }: ResultMetadataProps) {
  const displayId = session?.id ?? sessionId ?? "";
  const displayDate = session?.completed_at ?? completedAt ?? null;

  return (
    <header className="border-b border-border pb-6">
      <h1 className="text-h1 font-bold text-foreground">Your Screening Results</h1>
      <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-body-sm text-muted-foreground">
        <span>Completed - {formatDate(displayDate)}</span>
        {displayId && (
          <span className="font-mono text-caption text-muted-foreground/70">
            Session {displayId.slice(0, 8)}...
          </span>
        )}
      </div>
    </header>
  );
}