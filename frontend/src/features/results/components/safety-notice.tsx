/**
 * safety-notice.tsx
 * Informational safety notice - always present on results page.
 * Plain HTML only - no external component dependencies.
 */
import React from "react";

export function SafetyNotice() {
  return (
    <div
      className="rounded-lg border border-warning bg-warning-muted p-5"
      role="note"
      aria-label="Important notice"
    >
      <div className="flex items-start gap-3">
        <svg
          className="h-5 w-5 shrink-0 mt-0.5 text-amber-600"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
          aria-hidden="true"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M12 9v4m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"
          />
        </svg>
        <div>
          <p className="font-semibold text-amber-900 mb-2">Important Information</p>
          <p className="text-body-sm text-amber-800 leading-relaxed">
            This screening is informational and is intended to support health awareness.
            It does not constitute a medical diagnosis and does not replace consultation
            with a qualified healthcare professional.
          </p>
          <p className="text-body-sm text-amber-800 leading-relaxed mt-2">
            If you have concerns about your health, please speak with a healthcare provider.
          </p>
        </div>
      </div>
    </div>
  );
}