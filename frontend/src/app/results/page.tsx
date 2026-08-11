/**
 * frontend/src/app/results/page.tsx
 * Route: /results?session={session_id}
 */
import React from "react";
import type { Metadata } from "next";
import { AppLayout } from "@/components/layout";
import { ResultsShell } from "@/features/results";

export const metadata: Metadata = {
  title: "Screening Results | Anveksha",
  description: "View your completed health screening assessment, insights, and recommendations.",
  robots: { index: false, follow: false },
};

interface ResultsPageProps {
  searchParams: Promise<{ session?: string }>;
}

export default async function ResultsPage({ searchParams }: ResultsPageProps) {
  const params = await searchParams;
  const sessionId = params.session ?? null;
  return (
    <AppLayout title="Screening Results">
      <ResultsShell sessionId={sessionId} />
    </AppLayout>
  );
}