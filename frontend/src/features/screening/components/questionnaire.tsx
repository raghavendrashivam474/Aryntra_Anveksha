/**
 * questionnaire.tsx
 * M9.2.3-M9.2.8 ← Full questionnaire flow.
 *
 * Responsibilities:
 *   - Load questions from backend
 *   - Render one question at a time via QuestionRenderer
 *   - Handle answer state via ScreeningContext
 *   - Submit each response to backend on Next
 *   - Navigate previous / next
 *   - Show progress via ProgressBar
 *   - Transition to review step when all questions answered
 *
 * What this does NOT do:
 *   - Risk calculation
 *   - AI inference
 *   - Clinical recommendations
 *   - Final submission (that is ReviewSubmit)
 */
"use client";

import React from "react";
import { useQuestions } from "@/hooks/use-questions";
import { useSubmitResponse } from "@/hooks/use-screening";
import { useScreeningContext } from "../screening-context";
import { validateAnswer } from "../validation";
import { QuestionRenderer } from "./question-renderer";
import { ProgressBar } from "./progress-bar";
import { LoadingSpinner } from "@/components/feedback/loading";
import { ErrorState } from "@/components/feedback/error-state";

export function Questionnaire() {
  const {
    session,
    answers,
    setAnswer,
    markPersisted,
    markError,
    clearError,
    currentIndex,
    setCurrentIndex,
    setStep,
  } = useScreeningContext();

  const { data: questions, isLoading, isError, refetch } = useQuestions();
  const submitResponse = useSubmitResponse();

  // Guard ← session must exist before reaching this step
  if (!session) {
    return (
      <ErrorState
        title="Session not found"
        description="No active screening session. Please start over."
      />
    );
  }

  // Loading questions
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center space-y-4">
          <LoadingSpinner size="lg" />
          <p className="text-sm text-gray-500">Loading screening questions←</p>
        </div>
      </div>
    );
  }

  // Questions unavailable
  if (isError || !questions) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4">
        <div className="w-full max-w-md">
          <ErrorState
            title="Questions unavailable"
            description="We could not load the screening questions. Please try again."
            action={
              <button
                type="button"
                onClick={() => refetch()}
                className="mt-4 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold
                  text-white hover:bg-blue-700 focus:outline-none focus:ring-2
                  focus:ring-blue-500 focus:ring-offset-2 transition-colors"
              >
                Try Again
              </button>
            }
          />
        </div>
      </div>
    );
  }

  // Empty questions ← backend seeding issue
  if (questions.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4">
        <ErrorState
          title="No questions available"
          description="The screening questionnaire has no questions configured. Please contact support."
        />
      </div>
    );
  }

  // Sort by order to match backend ordering
  const sorted = [...questions].sort((a, b) => a.order - b.order);
  const total = sorted.length;
  const question = sorted[currentIndex];
  const localAnswer = answers[question.id];
  const currentValue = localAnswer?.value ?? "";
  const currentError = localAnswer?.error ?? null;
  const isPersisting = submitResponse.isPending;

  // Validate current answer
  const validationError = validateAnswer(
    currentValue,
    question.answer_type,
    question.required
  );

  const isFirst = currentIndex === 0;
  const isLast = currentIndex === total - 1;
  const canAdvance = !validationError && currentValue.trim() !== "";

  // Handle answer change
  function handleChange(value: string) {
    setAnswer(question.id, value);
    clearError(question.id);
  }

  // Submit current response then move forward
  async function handleNext() {
    if (!canAdvance || isPersisting) return;

    // Optimistically clear error
    clearError(question.id);

    try {
      await submitResponse.mutateAsync({
        session_id: session!.id,
        question_id: question.id,
        answer: currentValue.trim(),
      });

      markPersisted(question.id);

      if (isLast) {
        setStep("review");
      } else {
        setCurrentIndex(currentIndex + 1);
      }
    } catch {
      markError(
        question.id,
        "Your response could not be saved. Your answer has been preserved. Please retry."
      );
    }
  }

  // Navigate backwards ← no API call needed
  function handleBack() {
    if (isFirst) {
      setStep("introduction");
    } else {
      setCurrentIndex(currentIndex - 1);
    }
  }

  // Allow Enter key to advance
  function handleKeyDown(e: React.KeyboardEvent) {
    if (e.key === "Enter" && canAdvance && !isPersisting) {
      handleNext();
    }
  }

  return (
    <div
      className="min-h-screen bg-gray-50 flex items-center justify-center px-4 py-12"
      onKeyDown={handleKeyDown}
    >
      <div className="w-full max-w-xl">

        {/* Progress */}
        <div className="mb-6">
          <ProgressBar current={currentIndex + 1} total={total} />
        </div>

        {/* Question card */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8 space-y-6">

          {/* Category badge */}
          <div>
            <span className="inline-block rounded-full bg-blue-50 px-3 py-1
              text-xs font-medium text-blue-700 capitalize">
              {question.category.replace(/_/g, " ")}
            </span>
          </div>

          {/* Question + answer input */}
          <QuestionRenderer
            question={question}
            value={currentValue}
            onChange={handleChange}
            error={currentError}
            disabled={isPersisting}
          />

          {/* Persist error */}
          {currentError && (
            <div
              role="alert"
              className="rounded-lg bg-red-50 border border-red-200 px-4 py-3
                text-sm text-red-700"
            >
              {currentError}
            </div>
          )}

          {/* Required hint */}
          {question.required && !currentValue && (
            <p className="text-xs text-gray-400">
              * This question is required before continuing.
            </p>
          )}

          {/* Navigation */}
          <div className="flex items-center gap-3 pt-2">
            <button
              type="button"
              onClick={handleBack}
              disabled={isPersisting}
              className="flex-none rounded-lg border border-gray-300 bg-white px-4 py-2.5
                text-sm font-medium text-gray-600 hover:bg-gray-50
                focus:outline-none focus:ring-2 focus:ring-gray-300
                disabled:opacity-50 disabled:cursor-not-allowed
                transition-colors duration-150"
            >
              ← Back
            </button>

            <button
              type="button"
              onClick={handleNext}
              disabled={!canAdvance || isPersisting}
              aria-busy={isPersisting}
              className="flex-1 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold
                text-white shadow-sm hover:bg-blue-700
                focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
                disabled:opacity-50 disabled:cursor-not-allowed
                transition-colors duration-150"
            >
              {isPersisting
                ? "Saving←"
                : isLast
                ? "Review Answers"
                : "Next ?"}
            </button>
          </div>
        </div>

        {/* Answered count beneath card */}
        <p className="mt-4 text-center text-xs text-gray-400">
          {Object.values(answers).filter((a) => a.persisted).length} of {total} answered
        </p>
      </div>
    </div>
  );
}
