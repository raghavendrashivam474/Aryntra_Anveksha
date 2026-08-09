/**
 * progress-bar.tsx
 * M9.2.5 � Visual progress through the questionnaire.
 */
"use client";

import React from "react";

interface ProgressBarProps {
  current: number;  // 1-based
  total: number;
}

export function ProgressBar({ current, total }: ProgressBarProps) {
  const pct = total > 0 ? Math.round((current / total) * 100) : 0;

  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-gray-500">
          Question {current} of {total}
        </span>
        <span className="text-xs font-medium text-gray-500">{pct}%</span>
      </div>
      <div
        role="progressbar"
        aria-valuenow={current}
        aria-valuemin={1}
        aria-valuemax={total}
        aria-label={`Question ${current} of ${total}`}
        className="h-2 w-full rounded-full bg-gray-200 overflow-hidden"
      >
        <div
          className="h-full rounded-full bg-blue-500 transition-all duration-300 ease-out"
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
