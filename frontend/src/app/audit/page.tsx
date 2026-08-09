import type { Metadata } from "next";
import { AppLayout } from "@/components/layout";
import { PageHeader } from "@/components/layout";
import { EmptyState } from "@/components/feedback";
import { Construction } from "lucide-react";

export const metadata: Metadata = { title: "Audit" };

export default function AuditPage() {
  return (
    <AppLayout title="Audit">
      <PageHeader
        title="Audit"
        description="Compliance audit trail will be implemented in M9.6."
      />
      <EmptyState
        icon={<Construction className="h-12 w-12" />}
        title="Coming in M9.6"
        description="Compliance audit trail will be implemented in M9.6."
      />
    </AppLayout>
  );
}
