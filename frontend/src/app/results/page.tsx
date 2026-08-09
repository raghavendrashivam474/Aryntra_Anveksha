import type { Metadata } from "next";
import { AppLayout } from "@/components/layout";
import { PageHeader } from "@/components/layout";
import { EmptyState } from "@/components/feedback";
import { Construction } from "lucide-react";

export const metadata: Metadata = { title: "Results" };

export default function ResultsPage() {
  return (
    <AppLayout title="Results">
      <PageHeader
        title="Results"
        description="Screening results, risk assessments, and AI insights will be implemented in M9.3."
      />
      <EmptyState
        icon={<Construction className="h-12 w-12" />}
        title="Coming in M9.3"
        description="Screening results, risk assessments, and AI insights will be implemented in M9.3."
      />
    </AppLayout>
  );
}
