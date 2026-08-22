"use client";

import React from "react";
import { Clock, FileQuestion, Brain, Sparkles, Shield, ArrowRight, ChevronLeft } from "lucide-react";
import { useScreeningContext } from "../screening-context";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export function ScreeningIntroduction() {
  const { patient, setStep } = useScreeningContext();

  return (
    <div className="max-w-2xl mx-auto py-4 animate-in fade-in duration-300">
      {/* Stepper Header */}
      <div className="flex items-center justify-center gap-2 mb-8 text-xs font-medium text-muted-foreground">
        <span className="text-brand-green font-medium">1. Profile</span>
        <span>-</span>
        <span className="flex items-center gap-1.5 text-primary font-semibold bg-primary/10 px-3 py-1 rounded-full">
          2. Screening Intro
        </span>
        <span>-</span>
        <span>3. Review</span>
        <span>-</span>
        <span>4. Assessment</span>
      </div>

      <Card className="p-6 sm:p-8 shadow-sm border-border/80">
        <div className="text-center mb-8">
          <span className="text-caption font-semibold text-primary uppercase tracking-wider bg-primary/10 px-3 py-1 rounded-full">
            Ready to Begin
          </span>
          <h1 className="text-h2 font-bold text-foreground mt-3">Your Health Screening</h1>
          {patient && (
            <p className="text-body-sm text-muted-foreground mt-1">
              Screening prepared for <span className="font-semibold text-foreground">{patient.full_name}</span>
            </p>
          )}
        </div>

        {/* Feature Highlights Grid */}
        <div className="grid grid-cols-2 gap-4 mb-8">
          <div className="p-4 rounded-xl bg-muted/40 border border-border/60">
            <div className="flex items-center gap-2.5 mb-1.5">
              <Clock className="w-5 h-5 text-primary" />
              <h3 className="font-semibold text-body-sm">Time Required</h3>
            </div>
            <p className="text-caption text-muted-foreground">Approx. 10 to 15 minutes</p>
          </div>

          <div className="p-4 rounded-xl bg-muted/40 border border-border/60">
            <div className="flex items-center gap-2.5 mb-1.5">
              <FileQuestion className="w-5 h-5 text-primary" />
              <h3 className="font-semibold text-body-sm">Questions</h3>
            </div>
            <p className="text-caption text-muted-foreground">20 to 30 questions</p>
          </div>

          <div className="p-4 rounded-xl bg-muted/40 border border-border/60">
            <div className="flex items-center gap-2.5 mb-1.5">
              <Brain className="w-5 h-5 text-brand-green" />
              <h3 className="font-semibold text-body-sm">AI-Assisted</h3>
            </div>
            <p className="text-caption text-muted-foreground">Contextual explanation & reasoning</p>
          </div>

          <div className="p-4 rounded-xl bg-muted/40 border border-border/60">
            <div className="flex items-center gap-2.5 mb-1.5">
              <Sparkles className="w-5 h-5 text-brand-green" />
              <h3 className="font-semibold text-body-sm">Actionable</h3>
            </div>
            <p className="text-caption text-muted-foreground">Personalized health recommendations</p>
          </div>
        </div>

        {/* Disclaimer Notice */}
        <div className="rounded-xl bg-amber-500/10 border border-amber-500/20 p-4 mb-8 flex gap-3">
          <Shield className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <h4 className="text-caption font-semibold text-amber-800 uppercase tracking-wide">Preventive Health Disclaimer</h4>
            <p className="text-caption text-amber-900/80 leading-relaxed">
              This screening is an informational preventive tool and does not constitute a medical diagnosis. Always consult a qualified physician for clinical advice.
            </p>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row gap-3">
          <Button
            type="button"
            variant="outline"
            onClick={() => setStep("patient-entry")}
            className="sm:w-1/3 rounded-full h-12"
          >
            <ChevronLeft className="w-4 h-4 mr-1" />
            Back
          </Button>
          <Button
            type="button"
            onClick={() => setStep("questionnaire")}
            className="sm:w-2/3 rounded-full h-12 text-body font-medium shadow-sm"
          >
            Begin Screening
            <ArrowRight className="w-4 h-4 ml-1" />
          </Button>
        </div>
      </Card>
    </div>
  );
}