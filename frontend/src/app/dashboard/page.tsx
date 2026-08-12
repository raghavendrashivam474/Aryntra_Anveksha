/**
 * dashboard/page.tsx
 *
 * M9.4 — Dashboard & Analytics
 *
 * Replaces the M9.1 placeholder with the real DashboardShell.
 * This file is a Server Component (no "use client") —
 * it just sets metadata and delegates rendering to the shell.
 */
import type { Metadata } from "next";
import { AppLayout } from "@/components/layout";
import { DashboardShell } from "@/features/analytics";

export const metadata: Metadata = {
  title: "Dashboard",
};

export default function DashboardPage() {
  return (
    <AppLayout title="Dashboard">
      <DashboardShell />
    </AppLayout>
  );
}
