import type { Metadata } from "next";
import { AppLayout } from "@/components/layout";
import { PageHeader } from "@/components/layout";
import { EmptyState } from "@/components/feedback";
import { Construction } from "lucide-react";

export const metadata: Metadata = { title: "Reports" };

export default function ReportsPage() {
  return (
    <AppLayout title="Reports">
      <PageHeader
        title="Reports"
        description="Report generation and export will be implemented in M9.5."
      />
      <EmptyState
        icon={<Construction className="h-12 w-12" />}
        title="Coming in M9.5"
        description="Report generation and export will be implemented in M9.5."
      />
    </AppLayout>
  );
}
