"use client";

import React, { useState } from "react";
import { ChevronLeft, ChevronRight, Shield } from "lucide-react";
import { useQuestions } from "@/hooks/use-questions";
import { useSubmitResponse } from "@/hooks/use-screening";
import { validateAnswer } from "../validation";
import { useScreeningContext } from "../screening-context";
import { QuestionRenderer } from "./question-renderer";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils/cn";

export function Questionnaire() {
  const {
    session,
    answers,
    setAnswer,
    markPersisted,
    markError,
    currentIndex,
    setCurrentIndex,
    setStep,
  } = useScreeningContext();

  const { data: questions, isLoading, isError } = useQuestions();
  const submitResponse = useSubmitResponse();
  const [localError, setLocalError] = useState<string | null>(null);

  if (isLoading) {
    return (
      <div className="max-w-3xl mx-auto py-12 text-center space-y-4">
        <div className="w-10 h-10 border-4 border-primary border-t-transparent rounded-full animate-spin mx-auto" />
        <p className="text-body-sm text-muted-foreground">Loading screening questions...</p>
      </div>
    );
  }

  if (isError || !questions || questions.length === 0) {
    return (
      <Card className="max-w-lg mx-auto p-8 text-center space-y-4 my-12">
        <h2 className="text-h3 font-bold text-foreground">Unable to load screening</h2>
        <p className="text-body-sm text-muted-foreground">
          We could not fetch the screening questions. Please check your network connection and try again.
        </p>
        <Button onClick={() => window.location.reload()} variant="outline">
          Retry
        </Button>
      </Card>
    );
  }

  const sortedQuestions = [...questions].sort((a, b) => a.order - b.order);
  const total = sortedQuestions.length;
  const currentQuestion = sortedQuestions[currentIndex];
  const currentAnswer = answers[currentQuestion.id];
  const currentValue = currentAnswer?.value ?? "";

  const categories = Array.from(new Set(sortedQuestions.map((q) => q.category)));

  async function handleNext() {
    setLocalError(null);

    const validationErr = validateAnswer(
      currentValue,
      currentQuestion.answer_type,
      currentQuestion.required
    );

    if (validationErr) {
      setLocalError(validationErr);
      return;
    }

    if (currentValue.trim() !== "") {
      try {
        await submitResponse.mutateAsync({
          session_id: session!.id,
          question_id: currentQuestion.id,
          answer: currentValue.trim(),
        });
        markPersisted(currentQuestion.id);
      } catch {
        markError(currentQuestion.id, "Failed to save response");
      }
    }

    if (currentIndex < total - 1) {
      setCurrentIndex(currentIndex + 1);
    } else {
      setStep("review");
    }
  }

  function handleBack() {
    setLocalError(null);
    if (currentIndex > 0) {
      setCurrentIndex(currentIndex - 1);
    } else {
      setStep("introduction");
    }
  }

  const progressPct = Math.round(((currentIndex + 1) / total) * 100);

  return (
    <div className="max-w-4xl mx-auto py-2 space-y-6 animate-in fade-in duration-300">
      <div className="flex items-center justify-between text-caption font-medium text-muted-foreground border-b border-border pb-4">
        <div className="flex items-center gap-2">
          <span className="text-brand-green font-semibold">Patient</span>
          <span>-</span>
          <span className="text-primary font-bold bg-primary/10 px-3 py-1 rounded-full">
            Questions
          </span>
          <span>-</span>
          <span>Review</span>
          <span>-</span>
          <span>Complete</span>
        </div>
        <div className="text-foreground font-semibold">
          Progress <span className="text-primary">{currentIndex + 1}</span> / {total}
        </div>
      </div>

      <div className="grid md:grid-cols-4 gap-6">
        <div className="hidden md:block space-y-1.5">
          <h4 className="text-overline text-muted-foreground mb-3 px-2">Categories</h4>
          {categories.map((cat) => {
            const isCurrentCat = currentQuestion.category === cat;
            return (
              <div
                key={cat}
                className={cn(
                  "px-3 py-2 rounded-lg text-body-sm font-medium capitalize transition-colors",
                  isCurrentCat
                    ? "bg-white border border-border shadow-xs text-primary font-semibold"
                    : "text-muted-foreground"
                )}
              >
                {cat.replace(/_/g, " ")}
              </div>
            );
          })}
        </div>

        <Card className="md:col-span-3 p-6 sm:p-8 border-border/80 shadow-sm flex flex-col justify-between min-h-[420px]">
          <div>
            <div className="flex items-center justify-between mb-6">
              <span className="text-overline text-primary bg-primary/10 px-2.5 py-1 rounded-full capitalize">
                {currentQuestion.category.replace(/_/g, " ")}
              </span>
              <div className="w-24 bg-muted h-2 rounded-full overflow-hidden">
                <div
                  className="bg-primary h-full transition-all duration-300"
                  style={{ width: `${progressPct}%` }}
                />
              </div>
            </div>

            <QuestionRenderer
              question={currentQuestion}
              value={currentValue}
              onChange={(val) => {
                setLocalError(null);
                setAnswer(currentQuestion.id, val);
              }}
              error={localError}
            />
          </div>

          <div className="pt-8 border-t border-border/60 flex items-center justify-between gap-4 mt-8">
            <Button
              type="button"
              variant="outline"
              onClick={handleBack}
              className="rounded-full px-6"
            >
              <ChevronLeft className="w-4 h-4 mr-1" /> Back
            </Button>

            <div className="flex items-center gap-3">
              <Button
                type="button"
                onClick={handleNext}
                loading={submitResponse.isPending}
                className="rounded-full px-8 shadow-sm"
              >
                {currentIndex === total - 1 ? "Review Answers" : "Next"}
                <ChevronRight className="w-4 h-4 ml-1" />
              </Button>
            </div>
          </div>
        </Card>
      </div>

      <div className="flex items-center justify-center gap-2 text-caption text-muted-foreground pt-4">
        <Shield className="w-4 h-4 text-brand-green" />
        <span>Your answers are private and secure under strict health data privacy standards.</span>
      </div>
    </div>
  );
}