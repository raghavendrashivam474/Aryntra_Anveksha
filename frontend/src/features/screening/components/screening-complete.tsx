"use client";

import React from "react";
import { CheckCircle2, Shield, ArrowRight, RotateCcw } from "lucide-react";
import { useScreeningContext } from "../screening-context";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export function ScreeningComplete() {
  const { completedSessionId } = useScreeningContext();

  return (
    <div className="max-w-md mx-auto py-12 text-center animate-in fade-in duration-300">
      <Card className="p-8 space-y-6 shadow-md border-border/80">
        <div className="w-16 h-16 bg-brand-green/10 text-brand-green rounded-full flex items-center justify-center mx-auto">
          <CheckCircle2 className="w-10 h-10" />
        </div>

        <div className="space-y-2">
          <h1 className="text-h2 font-bold text-foreground">Assessment Ready</h1>
          <p className="text-body-sm text-muted-foreground">
            Your health responses have been analyzed and your assessment report is now available.
          </p>
        </div>

        <div className="rounded-xl bg-amber-500/10 border border-amber-500/20 p-4 text-left flex gap-3">
          <Shield className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
          <p className="text-caption text-amber-900/80 leading-relaxed">
            This report provides preventive health insights and is not a clinical medical diagnosis.
          </p>
        </div>

        <div className="space-y-3">
          <a href={completedSessionId ? `/results?session=${completedSessionId}` : "/results"} className="block w-full">
            <Button size="lg" className="w-full rounded-full h-12 text-body font-medium shadow-md">
              View Health Results & Insights
              <ArrowRight className="w-4 h-4 ml-1" />
            </Button>
          </a>

          <Button
            type="button"
            variant="outline"
            onClick={() => window.location.reload()}
            className="w-full rounded-full h-11 text-body-sm"
          >
            <RotateCcw className="w-4 h-4 mr-1.5" /> Start New Screening
          </Button>
        </div>
      </Card>
    </div>
  );
}
