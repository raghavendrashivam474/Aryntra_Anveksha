import type { Metadata } from "next";
import { AppLayout } from "@/components/layout";
import { PageHeader } from "@/components/layout";
import { EmptyState } from "@/components/feedback";
import { Construction } from "lucide-react";

export const metadata: Metadata = { title: "Dashboard" };

export default function DashboardPage() {
  return (
    <AppLayout title="Dashboard">
      <PageHeader
        title="Dashboard"
        description="Population analytics and dashboard will be implemented in M9.4."
      />
      <EmptyState
        icon={<Construction className="h-12 w-12" />}
        title="Coming in M9.4"
        description="Population analytics and dashboard will be implemented in M9.4."
      />
    </AppLayout>
  );
}
