/**
 * review-submit.tsx
 * M9.2.6 - Review all answers before final submission.
 * M9.2.7 - Handles submission, processing, and completion handoff.
 */
"use client";

import React, { useState } from "react";
import { useQuestions } from "@/hooks/use-questions";
import { useCompleteScreening } from "@/hooks/use-screening";
import { useScreeningContext } from "../screening-context";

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

  if (!session || !questions) {
    return null;
  }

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
      // Return to review with error - do not strand user on processing
      setStep("review");
      setSubmitError(
        "We could not complete the screening. Please try again."
      );
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-xl">

        {/* Header */}
        <div className="mb-8 text-center">
          <h1 className="text-2xl font-semibold text-gray-900">
            Review Your Answers
          </h1>
          <p className="mt-2 text-sm text-gray-500">
            Check your responses before submitting. You can edit any answer.
          </p>
        </div>

        {/* Submit error */}
        {submitError && (
          <div
            role="alert"
            className="mb-6 rounded-lg bg-red-50 border border-red-200 px-4 py-3
              text-sm text-red-700"
          >
            {submitError}
          </div>
        )}

        {/* Answer list */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 divide-y divide-gray-100">
          {sorted.map((q, index) => {
            const local = answers[q.id];
            const answered = local?.value?.trim();

            return (
              <div
                key={q.id}
                className="flex items-start justify-between gap-4 px-6 py-4"
              >
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-medium text-gray-400 capitalize mb-0.5">
                    {q.category.replace(/_/g, " ")} - Q{index + 1}
                  </p>
                  <p className="text-sm font-medium text-gray-900 leading-snug">
                    {q.question}
                  </p>
                  <p className={`mt-1 text-sm ${answered ? "text-gray-700" : "text-red-500 italic"}`}>
                    {answered || "No answer provided"}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => handleEdit(index)}
                  className="shrink-0 text-xs font-medium text-blue-600 hover:text-blue-800
                    focus:outline-none focus:underline transition-colors"
                  aria-label={`Edit answer for question ${index + 1}`}
                >
                  Edit
                </button>
              </div>
            );
          })}
        </div>

        {/* Actions */}
        <div className="mt-6 space-y-3">
          <button
            type="button"
            onClick={handleSubmit}
            className="w-full rounded-lg bg-blue-600 px-4 py-3 text-sm font-semibold
              text-white shadow-sm hover:bg-blue-700
              focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
              transition-colors duration-150"
          >
            Submit Screening
          </button>

          <button
            type="button"
            onClick={() => setStep("questionnaire")}
            className="w-full rounded-lg border border-gray-300 bg-white px-4 py-2.5
              text-sm font-medium text-gray-600 hover:bg-gray-50
              focus:outline-none focus:ring-2 focus:ring-gray-300
              transition-colors duration-150"
          >
            ← Back to Questions
          </button>
        </div>
      </div>
    </div>
  );
}
