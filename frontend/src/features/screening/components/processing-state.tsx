"use client";

import React from "react";
import { Check, Loader2, Activity } from "lucide-react";
import { Card } from "@/components/ui/card";

export function ProcessingState() {
  return (
    <div className="max-w-md mx-auto py-12 text-center animate-in fade-in duration-300">
      <Card className="p-8 space-y-6 shadow-md border-border/80">
        <div className="w-16 h-16 bg-primary/10 rounded-2xl flex items-center justify-center mx-auto text-primary relative">
          <Activity className="w-8 h-8 animate-pulse" />
        </div>

        <div className="space-y-2">
          <h2 className="text-h2 font-bold text-foreground">Analyzing Your Responses</h2>
          <p className="text-body-sm text-muted-foreground">
            Please wait while we generate your health assessment.
          </p>
        </div>

        <div className="space-y-3 text-left bg-muted/30 p-4 rounded-xl border border-border/60">
          <div className="flex items-center gap-3 text-body-sm font-medium text-foreground">
            <div className="w-5 h-5 rounded-full bg-brand-green/20 text-brand-green flex items-center justify-center">
              <Check className="w-3.5 h-3.5 stroke-[3]" />
            </div>
            <span>Responses received</span>
          </div>

          <div className="flex items-center gap-3 text-body-sm font-medium text-foreground">
            <div className="w-5 h-5 rounded-full bg-brand-green/20 text-brand-green flex items-center justify-center">
              <Check className="w-3.5 h-3.5 stroke-[3]" />
            </div>
            <span>Deterministic assessment completed</span>
          </div>

          <div className="flex items-center gap-3 text-body-sm font-medium text-primary">
            <Loader2 className="w-5 h-5 animate-spin text-primary" />
            <span>Generating AI insights...</span>
          </div>

          <div className="flex items-center gap-3 text-body-sm text-muted-foreground opacity-60">
            <div className="w-5 h-5 rounded-full border border-muted-foreground/40" />
            <span>Preparing personalized recommendations</span>
          </div>
        </div>

        <p className="text-caption text-muted-foreground">
          This takes just a few moments. Please do not refresh or close this page.
        </p>
      </Card>
    </div>
  );
}