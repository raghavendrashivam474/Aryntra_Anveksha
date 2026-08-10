/**
 * results-loading-skeleton.tsx
 * Loading skeleton for the results page.
 * Uses existing Skeleton from feedback/loading.
 */
import React from "react";
import { Skeleton } from "@/components/feedback/loading";
import { Card, CardContent } from "@/components/ui";

function SkeletonCard({ children }: { children: React.ReactNode }) {
  return (
    <Card>
      <CardContent className="p-6">{children}</CardContent>
    </Card>
  );
}

export function ResultsLoadingSkeleton() {
  return (
    <div
      className="space-y-6"
      role="status"
      aria-label="Loading your screening results"
      aria-busy="true"
    >
      <div className="border-b border-border pb-6">
        <Skeleton className="mb-2 h-8 w-2/3" />
        <Skeleton className="h-4 w-1/3" />
      </div>

      <SkeletonCard>
        <Skeleton className="mx-auto mb-4 h-12 w-1/3" />
        <Skeleton className="mx-auto mb-6 h-8 w-1/4" />
        <Skeleton className="h-3 w-full rounded-full" />
      </SkeletonCard>

      <SkeletonCard>
        <Skeleton className="mb-4 h-6 w-1/4" />
        <Skeleton className="mb-2 h-4 w-full" />
        <Skeleton className="mb-2 h-4 w-5/6" />
        <Skeleton className="h-4 w-4/6" />
      </SkeletonCard>

      <SkeletonCard>
        <Skeleton className="mb-5 h-6 w-1/3" />
        <div className="space-y-3">
          {[0, 1, 2].map((i) => (
            <Skeleton key={i} className="h-4 w-full" />
          ))}
        </div>
      </SkeletonCard>

      <SkeletonCard>
        <Skeleton className="mb-5 h-6 w-1/4" />
        <div className="space-y-3">
          {[0, 1, 2].map((i) => (
            <div key={i} className="rounded-lg border border-border p-4">
              <Skeleton className="mb-2 h-4 w-1/3" />
              <Skeleton className="h-3 w-full" />
            </div>
          ))}
        </div>
      </SkeletonCard>

      <span className="sr-only">Loading your screening results, please wait.</span>
    </div>
  );
}