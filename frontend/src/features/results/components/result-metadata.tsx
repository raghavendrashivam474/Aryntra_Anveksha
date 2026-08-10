/**
 * result-metadata.tsx
 * Page header showing screening metadata.
 * Uses existing formatDate from lib/utils.
 */
import React from "react";
import { formatDate } from "@/lib/utils";
import type { ScreeningSession } from "@/types";

interface ResultMetadataProps {
  session: ScreeningSession;
}

export function ResultMetadata({ session }: ResultMetadataProps) {
  return (
    <header className="border-b border-border pb-6">
      <h1 className="text-h1 font-bold text-foreground">Your Screening Results</h1>
      <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-body-sm text-muted-foreground">
        <span>Completed - {formatDate(session.completed_at)}</span>
        <span className="font-mono text-caption text-muted-foreground/70">
          Session {session.id.slice(0, 8)}...
        </span>
      </div>
    </header>
  );
}