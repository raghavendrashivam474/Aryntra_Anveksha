"use client";

import React from "react";
import { Calendar, FileText, ArrowLeft } from "lucide-react";
import Link from "next/link";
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
    <div className="space-y-4 pb-2 border-b border-border/60">
      <Link 
        href="/screening" 
        className="inline-flex items-center text-caption font-medium text-muted-foreground hover:text-primary transition-colors"
      >
        <ArrowLeft className="w-3.5 h-3.5 mr-1" /> Back to Screening
      </Link>
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
        <div>
          <h1 className="text-h2 font-bold text-foreground tracking-tight">Your Health Assessment</h1>
          <div className="flex items-center gap-3 mt-1 text-body-sm text-muted-foreground">
            <span className="flex items-center gap-1">
              <Calendar className="w-3.5 h-3.5 text-primary" /> {formatDate(displayDate)}
            </span>
            {displayId && (
              <span className="flex items-center gap-1 font-mono text-caption text-muted-foreground/70">
                <FileText className="w-3.5 h-3.5" /> ID: {displayId.slice(0, 8)}
              </span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
