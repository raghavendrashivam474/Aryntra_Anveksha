import type { Metadata } from "next";
import { AppLayout } from "@/components/layout";
import { PageHeader } from "@/components/layout";
import { EmptyState } from "@/components/feedback";
import { Construction } from "lucide-react";

export const metadata: Metadata = { title: "Screening" };

export default function ScreeningPage() {
  return (
    <AppLayout title="Screening">
      <PageHeader
        title="Screening"
        description="Patient health screening workflow will be implemented in M9.2."
      />
      <EmptyState
        icon={<Construction className="h-12 w-12" />}
        title="Coming in M9.2"
        description="Patient health screening workflow will be implemented in M9.2."
      />
    </AppLayout>
  );
}
