/**
 * page.tsx  (Overview / Home)
 *
 * Landing page of the Anveksha application.
 * Shows:
 *   - Navigation to all sections
 *   - Platform capability summary
 *   - Backend health status (via header indicator)
 */
import type { Metadata } from "next";
import Link from "next/link";
import {
  ClipboardList,
  Activity,
  BarChart3,
  FileText,
  Shield,
  ArrowRight,
} from "lucide-react";
import { AppLayout } from "@/components/layout";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui";

export const metadata: Metadata = {
  title: "Overview",
};

const SECTIONS = [
  {
    title:       "Screening",
    description: "Conduct AI-assisted health screenings for patients",
    href:        "/screening",
    icon:        ClipboardList,
    milestone:   "M9.2",
  },
  {
    title:       "Results",
    description: "View assessment results, risk levels, and AI insights",
    href:        "/results",
    icon:        Activity,
    milestone:   "M9.3",
  },
  {
    title:       "Dashboard",
    description: "Population analytics, trends, and KPI overview",
    href:        "/dashboard",
    icon:        BarChart3,
    milestone:   "M9.4",
  },
  {
    title:       "Reports",
    description: "Generate, view, and export health screening reports",
    href:        "/reports",
    icon:        FileText,
    milestone:   "M9.5",
  },
  {
    title:       "Audit",
    description: "Compliance audit trail and event history",
    href:        "/audit",
    icon:        Shield,
    milestone:   "M9.6",
  },
];

export default function OverviewPage() {
  return (
    <AppLayout title="Overview">
      {/* Hero section */}
      <div className="mb-8">
        <h2 className="text-h1 font-bold text-foreground">
          Aryntra Anveksha
        </h2>
        <p className="text-body text-muted-foreground mt-2 max-w-2xl">
          AI-assisted health screening platform. Conduct screenings,
          assess risk levels with deterministic scoring and AI insights,
          and generate comprehensive health reports.
        </p>
      </div>

      {/* Section navigation cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {SECTIONS.map((section) => {
          const Icon = section.icon;
          return (
            <Card
              key={section.href}
              className="group hover:shadow-md transition-shadow duration-200"
            >
              <CardHeader className="pb-3">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                    <Icon
                      className="h-5 w-5 text-primary"
                      aria-hidden="true"
                    />
                  </div>
                  <span className="text-caption text-muted-foreground bg-muted px-2 py-0.5 rounded-full">
                    {section.milestone}
                  </span>
                </div>
                <CardTitle className="mt-3">{section.title}</CardTitle>
                <CardDescription>{section.description}</CardDescription>
              </CardHeader>
              <CardContent className="pt-0">
                {/*
                  Use a plain Link styled as a button.
                  Avoids Radix Slot constraint (asChild requires
                  exactly one React element child with no siblings).
                */}
                <Link
                  href={section.href}
                  className={[
                    "inline-flex w-full items-center justify-center gap-2",
                    "rounded-md border border-border bg-transparent",
                    "px-4 h-9 text-label font-medium text-foreground",
                    "transition-colors duration-150",
                    "hover:bg-primary hover:text-primary-foreground hover:border-primary",
                    "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                  ].join(" ")}
                >
                  Open {section.title}
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Foundation note */}
      <div className="mt-8 rounded-xl border border-border bg-muted/40 p-4">
        <p className="text-body-sm text-muted-foreground">
          <strong className="text-foreground">M9.1 Foundation established.</strong>{" "}
          Design system, component library, API integration layer, and application
          shell are complete. Feature screens (M9.2–M9.6) build on this foundation.
        </p>
      </div>
    </AppLayout>
  );
}