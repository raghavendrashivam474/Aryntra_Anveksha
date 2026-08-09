/**
 * screening-complete.tsx
 * M9.2.7 � Shown after successful completion.
 * Hands off to M9.3 results experience via sessionId.
 */
"use client";

import React from "react";
import { useScreeningContext } from "../screening-context";

export function ScreeningComplete() {
  const { completedSessionId } = useScreeningContext();

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md text-center">

        {/* Success icon */}
        <div
          aria-hidden="true"
          className="mx-auto mb-6 flex h-16 w-16 items-center justify-center
            rounded-full bg-green-100"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            className="h-8 w-8 text-green-600"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={2}
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M5 13l4 4L19 7"
            />
          </svg>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8 space-y-4">
          <h1 className="text-2xl font-semibold text-gray-900">
            Screening Completed
          </h1>

          <p className="text-sm text-gray-600 leading-relaxed">
            Your responses have been processed and your assessment is ready.
          </p>

          <div className="rounded-lg bg-amber-50 border border-amber-200 px-4 py-3">
            <p className="text-xs text-amber-700 leading-relaxed">
              This assessment is an informational screening only and does not
              constitute a medical diagnosis. Please consult a qualified
              healthcare professional for medical advice.
            </p>
          </div>

          {/* M9.3 handoff � results page will use sessionId */}
          <a
            href={completedSessionId ? `/results?session=${completedSessionId}` : "/results"}
            className="block w-full rounded-lg bg-blue-600 px-4 py-3 text-sm font-semibold
              text-white shadow-sm hover:bg-blue-700
              focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
              transition-colors duration-150 text-center"
          >
            View Results
          </a>

          <button
            type="button"
            onClick={() => window.location.reload()}
            className="w-full rounded-lg border border-gray-300 bg-white px-4 py-2.5
              text-sm font-medium text-gray-500 hover:bg-gray-50
              focus:outline-none focus:ring-2 focus:ring-gray-300
              transition-colors duration-150"
          >
            Start New Screening
          </button>
        </div>
      </div>
    </div>
  );
}
