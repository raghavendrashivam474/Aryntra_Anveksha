"use client";

import React from "react";
import { Download, FileText, BarChart, ShieldCheck } from "lucide-react";
import { AppLayout } from "@/components/layout";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export default function ReportsPage() {
  const handleDownload = (type: string) => {
    alert(`Report export boundary reached: ${type} download requested.`);
  };

  return (
    <AppLayout title="Reports">
      <div className="max-w-4xl mx-auto space-y-8 py-4">
        <div>
          <h1 className="text-h2 font-bold text-foreground">Download Health Reports</h1>
          <p className="text-body-sm text-muted-foreground mt-1">
            Export comprehensive assessment results, AI insights, and historical trend documentation.
          </p>
        </div>

        <div className="grid sm:grid-cols-3 gap-6">
          <Card className="p-6 border-border/80 shadow-sm flex flex-col justify-between hover:shadow-md transition-shadow">
            <div className="space-y-3">
              <div className="p-3 bg-primary/10 text-primary w-fit rounded-xl">
                <FileText className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-body">Summary Report</h3>
              <p className="text-caption text-muted-foreground">
                High-level overview of risk scores, key findings, and immediate recommendations.
              </p>
            </div>
            <Button onClick={() => handleDownload("Summary Report")} variant="outline" className="w-full mt-6 rounded-full">
              <Download className="w-4 h-4 mr-2" /> Export PDF
            </Button>
          </Card>

          <Card className="p-6 border-border/80 shadow-sm flex flex-col justify-between hover:shadow-md transition-shadow">
            <div className="space-y-3">
              <div className="p-3 bg-brand-green/10 text-brand-green w-fit rounded-xl">
                <ShieldCheck className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-body">Detailed Clinical Report</h3>
              <p className="text-caption text-muted-foreground">
                Complete assessment including itemized question responses and AI reasoning.
              </p>
            </div>
            <Button onClick={() => handleDownload("Detailed Report")} variant="outline" className="w-full mt-6 rounded-full">
              <Download className="w-4 h-4 mr-2" /> Export PDF
            </Button>
          </Card>

          <Card className="p-6 border-border/80 shadow-sm flex flex-col justify-between hover:shadow-md transition-shadow">
            <div className="space-y-3">
              <div className="p-3 bg-primary/10 text-primary w-fit rounded-xl">
                <BarChart className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-body">Trend Comparison</h3>
              <p className="text-caption text-muted-foreground">
                Longitudinal analysis comparing risk scores across multiple screening sessions.
              </p>
            </div>
            <Button onClick={() => handleDownload("Trend Report")} variant="outline" className="w-full mt-6 rounded-full">
              <Download className="w-4 h-4 mr-2" /> Export PDF
            </Button>
          </Card>
        </div>
      </div>
    </AppLayout>
  );
}
