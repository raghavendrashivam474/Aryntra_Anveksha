/**
 * processing-state.tsx
 * M9.2.7 � Shown while backend completes the screening.
 * Deterministic scoring + AI processing both happen server-side.
 */
"use client";

import React from "react";

export function ProcessingState() {
  return (
    <div
      className="min-h-screen bg-gray-50 flex items-center justify-center px-4"
      aria-live="polite"
      aria-busy="true"
    >
      <div className="text-center space-y-6 max-w-sm">

        {/* Spinner */}
        <div
          aria-hidden="true"
          className="mx-auto h-14 w-14 rounded-full border-4
            border-blue-200 border-t-blue-600 animate-spin"
        />

        <div className="space-y-2">
          <h1 className="text-xl font-semibold text-gray-900">
            Completing your screening
          </h1>
          <p className="text-sm text-gray-500 leading-relaxed">
            Please wait while we prepare your assessment.
            This only takes a moment.
          </p>
        </div>

        <p className="text-xs text-gray-400">
          Do not close this page.
        </p>
      </div>
    </div>
  );
}
