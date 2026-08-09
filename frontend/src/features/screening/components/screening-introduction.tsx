/**
 * screening-introduction.tsx
 * M9.2.2 - Explains the screening before the first question.
 */
"use client";

import React from "react";
import { useScreeningContext } from "../screening-context";

const WHAT_TO_EXPECT = [
  "A series of health-related questions covering lifestyle, cardiovascular health, diabetes risk, and respiratory health.",
  "Each question requires a brief answer - most take only a few seconds.",
  "You can navigate back to change a previous answer before submitting.",
  "You will have a chance to review all your answers before final submission.",
];

const IMPORTANT_NOTICE =
  "This screening is an informational assessment tool only. It does not constitute a medical diagnosis or replace professional clinical evaluation. Please consult a qualified healthcare professional for medical advice.";

export function ScreeningIntroduction() {
  const { patient, setStep } = useScreeningContext();

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-lg">
        {/* Header */}
        <div className="mb-8 text-center">
          <div
            aria-hidden="true"
            className="mx-auto mb-4 flex h-14 w-14 items-center justify-center
              rounded-full bg-blue-100 text-blue-600"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className="h-7 w-7"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={1.5}
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M9 12h6m-3-3v6m-7 4h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
              />
            </svg>
          </div>
          <h1 className="text-2xl font-semibold text-gray-900">
            Health Screening
          </h1>
          {patient && (
            <p className="mt-1 text-sm text-gray-500">
              For{" "}
              <span className="font-medium text-gray-700">
                {patient.full_name}
              </span>
            </p>
          )}
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8 space-y-6">
          {/* What is this */}
          <section aria-labelledby="what-is-this">
            <h2
              id="what-is-this"
              className="text-sm font-semibold text-gray-900 uppercase tracking-wide mb-3"
            >
              What is this screening?
            </h2>
            <p className="text-sm text-gray-600 leading-relaxed">
              Anveksha&apos;s health screening helps identify potential risk
              factors across key health domains. Your responses are used to
              generate a personalised risk assessment.
            </p>
          </section>

          {/* What to expect */}
          <section aria-labelledby="what-to-expect">
            <h2
              id="what-to-expect"
              className="text-sm font-semibold text-gray-900 uppercase tracking-wide mb-3"
            >
              What to expect
            </h2>
            <ul className="space-y-2" role="list">
              {WHAT_TO_EXPECT.map((item, i) => (
                <li key={i} className="flex items-start gap-3 text-sm text-gray-600">
                  <span
                    aria-hidden="true"
                    className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center
                      rounded-full bg-blue-100 text-blue-600 text-xs font-bold"
                  >
                    {i + 1}
                  </span>
                  {item}
                </li>
              ))}
            </ul>
          </section>

          {/* Important notice */}
          <section
            aria-labelledby="important-notice"
            className="rounded-lg bg-amber-50 border border-amber-200 px-4 py-3"
          >
            <h2
              id="important-notice"
              className="text-xs font-semibold text-amber-800 uppercase tracking-wide mb-1"
            >
              Important Notice
            </h2>
            <p className="text-xs text-amber-700 leading-relaxed">
              {IMPORTANT_NOTICE}
            </p>
          </section>

          {/* CTA */}
          <button
            type="button"
            onClick={() => setStep("questionnaire")}
            className="w-full rounded-lg bg-blue-600 px-4 py-3 text-sm font-semibold
              text-white shadow-sm hover:bg-blue-700 focus:outline-none focus:ring-2
              focus:ring-blue-500 focus:ring-offset-2 transition-colors duration-150"
          >
            Begin Screening
          </button>

          <button
            type="button"
            onClick={() => setStep("patient-entry")}
            className="w-full rounded-lg border border-gray-300 bg-white px-4 py-2.5
              text-sm font-medium text-gray-600 hover:bg-gray-50 focus:outline-none
              focus:ring-2 focus:ring-gray-300 transition-colors duration-150"
          >
            ← Back
          </button>
        </div>
      </div>
    </div>
  );
}
