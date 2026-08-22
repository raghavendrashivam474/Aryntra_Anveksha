"use client";

import React, { useState } from "react";
import { Edit3, ArrowRight } from "lucide-react";
import { useQuestions } from "@/hooks/use-questions";
import { useCompleteScreening } from "@/hooks/use-screening";
import { useScreeningContext } from "../screening-context";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export function ReviewSubmit() {
  const {
    session,
    answers,
    setCurrentIndex,
    setStep,
    setCompletedSessionId,
  } = useScreeningContext();

  const { data: questions } = useQuestions();
  const completeScreening = useCompleteScreening();
  const [submitError, setSubmitError] = useState<string | null>(null);

  if (!session || !questions) return null;

  const sorted = [...questions].sort((a, b) => a.order - b.order);

  function handleEdit(index: number) {
    setCurrentIndex(index);
    setStep("questionnaire");
  }

  async function handleSubmit() {
    setSubmitError(null);
    setStep("processing");

    try {
      const result = await completeScreening.mutateAsync(session!.id);
      setCompletedSessionId(result.session.id);
      setStep("complete");
    } catch {
      setStep("review");
      setSubmitError("We could not complete the screening. Please try again.");
    }
  }

  return (
    <div className="max-w-2xl mx-auto py-4 space-y-6 animate-in fade-in duration-300">
      <div className="text-center space-y-2">
        <h1 className="text-h2 font-bold text-foreground">Review Your Answers</h1>
        <p className="text-body-sm text-muted-foreground">
          Please confirm your responses before generating your assessment.
        </p>
      </div>

      {submitError && (
        <div role="alert" className="rounded-xl bg-danger-muted border border-danger/30 p-4 text-body-sm text-red-700">
          {submitError}
        </div>
      )}

      <Card className="divide-y divide-border/60 border-border/80 shadow-sm overflow-hidden">
        {sorted.map((q, index) => {
          const local = answers[q.id];
          const answered = local?.value?.trim();

          return (
            <div key={q.id} className="p-4 sm:p-5 flex items-start justify-between gap-4 hover:bg-muted/20 transition-colors">
              <div className="space-y-1 flex-1">
                <span className="text-caption font-semibold text-primary uppercase tracking-wide">
                  Q{index + 1} - {q.category.replace(/_/g, " ")}
                </span>
                <p className="text-body-sm font-medium text-foreground">{q.question}</p>
                <p className={`text-body-sm font-semibold ${answered ? "text-brand-green" : "text-danger italic"}`}>
                  {answered || "No response"}
                </p>
              </div>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                onClick={() => handleEdit(index)}
                className="text-primary hover:text-primary-hover shrink-0"
              >
                <Edit3 className="w-3.5 h-3.5 mr-1" /> Edit
              </Button>
            </div>
          );
        })}
      </Card>

      <div className="space-y-3 pt-2">
        <Button
          type="button"
          onClick={handleSubmit}
          className="w-full rounded-full h-12 text-body font-medium shadow-md"
        >
          Looks Good, Submit Screening
          <ArrowRight className="w-4 h-4 ml-1" />
        </Button>

        <Button
          type="button"
          variant="outline"
          onClick={() => setStep("questionnaire")}
          className="w-full rounded-full h-11 text-body-sm"
        >
          Return to Questionnaire
        </Button>
      </div>
    </div>
  );
}