/**
 * dashboard-empty-state.tsx
 *
 * Shown when the system has no data yet (0 patients, 0 screenings).
 * This is NOT an error. It is a first-run / onboarding state.
 *
 * Uses a plain <a> tag for the CTA — consistent with ResultsActionBar
 * in results-shell.tsx and avoids Radix Slot / next/link jsdom issues.
 */
import React from "react";
import { Activity } from "lucide-react";
import { EmptyState } from "@/components/feedback";

export function DashboardEmptyState() {
  return (
    <div className="py-12">
      <EmptyState
        icon={<Activity className="h-12 w-12" />}
        title="No data yet"
        description="The dashboard will populate once screenings are completed. Start by running your first patient screening."
        action={
          <a
            href="/screening"
            className="inline-flex items-center justify-center rounded-md bg-primary px-4 py-2 text-label font-medium text-primary-foreground shadow-sm hover:bg-primary-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 transition-colors"
          >
            Start First Screening
          </a>
        }
      />
    </div>
  );
}
