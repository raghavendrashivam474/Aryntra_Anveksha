/**
 * question-renderer.tsx
 * M9.2.3 � Renders a single question based on its AnswerType.
 * Only implements types that exist in the backend contract:
 *   yes_no | scale | text | numeric | choice
 */
"use client";

import React from "react";
import type { ScreeningQuestion } from "@/types";
import type { AnswerType } from "@/types/enums";

interface QuestionRendererProps {
  question: ScreeningQuestion;
  value: string;
  onChange: (value: string) => void;
  error: string | null;
  disabled?: boolean;
}

export function QuestionRenderer({
  question,
  value,
  onChange,
  error,
  disabled = false,
}: QuestionRendererProps) {
  const inputId = `question-${question.id}`;
  const errorId = `question-${question.id}-error`;

  return (
    <div className="space-y-4">
      {/* Question text */}
      <div>
        <label
          htmlFor={inputId}
          className="block text-base font-medium text-gray-900 leading-snug"
        >
          {question.question}
          {question.required && (
            <span aria-hidden="true" className="ml-1 text-red-500">*</span>
          )}
        </label>
        {error && (
          <p id={errorId} role="alert" className="mt-1 text-xs text-red-600">
            {error}
          </p>
        )}
      </div>

      {/* Answer input � switch on type */}
      <AnswerInput
        question={question}
        value={value}
        onChange={onChange}
        disabled={disabled}
        inputId={inputId}
        errorId={error ? errorId : undefined}
      />
    </div>
  );
}

// --- Answer Inputs ------------------------------------------------------------

interface AnswerInputProps {
  question: ScreeningQuestion;
  value: string;
  onChange: (value: string) => void;
  disabled: boolean;
  inputId: string;
  errorId?: string;
}

function AnswerInput({
  question,
  value,
  onChange,
  disabled,
  inputId,
  errorId,
}: AnswerInputProps) {
  switch (question.answer_type as AnswerType) {
    case "yes_no":
      return (
        <YesNoInput
          inputId={inputId}
          value={value}
          onChange={onChange}
          disabled={disabled}
          errorId={errorId}
        />
      );

    case "scale":
      return (
        <ScaleInput
          inputId={inputId}
          value={value}
          onChange={onChange}
          disabled={disabled}
          errorId={errorId}
        />
      );

    case "choice":
      return (
        <ChoiceInput
          inputId={inputId}
          options={question.options ?? []}
          value={value}
          onChange={onChange}
          disabled={disabled}
          errorId={errorId}
        />
      );

    case "numeric":
      return (
        <NumericInput
          inputId={inputId}
          value={value}
          onChange={onChange}
          disabled={disabled}
          errorId={errorId}
        />
      );

    case "text":
      return (
        <TextInput
          inputId={inputId}
          value={value}
          onChange={onChange}
          disabled={disabled}
          errorId={errorId}
        />
      );

    default:
      return (
        <p className="text-sm text-gray-400 italic">
          Unsupported question type.
        </p>
      );
  }
}

// --- Yes / No -----------------------------------------------------------------

function YesNoInput({
  inputId,
  value,
  onChange,
  disabled,
}: Omit<AnswerInputProps, "question">) {
  return (
    <div
      role="group"
      aria-labelledby={inputId}
      className="flex gap-3"
    >
      {(["yes", "no"] as const).map((opt) => (
        <button
          key={opt}
          type="button"
          disabled={disabled}
          onClick={() => onChange(opt)}
          aria-pressed={value === opt}
          className={`
            flex-1 rounded-lg border py-3 text-sm font-medium capitalize
            transition-colors duration-150 focus:outline-none focus:ring-2
            focus:ring-blue-400 focus:ring-offset-2
            disabled:opacity-50 disabled:cursor-not-allowed
            ${value === opt
              ? "bg-blue-600 border-blue-600 text-white shadow-sm"
              : "bg-white border-gray-300 text-gray-700 hover:bg-gray-50"}
          `}
        >
          {opt === "yes" ? "Yes" : "No"}
        </button>
      ))}
    </div>
  );
}

// --- Scale (1�10) -------------------------------------------------------------

function ScaleInput({
  inputId,
  value,
  onChange,
  disabled,
}: Omit<AnswerInputProps, "question">) {
  const selected = Number(value);

  return (
    <div role="group" aria-labelledby={inputId} className="space-y-3">
      <div className="flex gap-2 flex-wrap">
        {Array.from({ length: 10 }, (_, i) => i + 1).map((n) => (
          <button
            key={n}
            type="button"
            disabled={disabled}
            onClick={() => onChange(String(n))}
            aria-pressed={selected === n}
            aria-label={`Scale ${n}`}
            className={`
              h-10 w-10 rounded-lg border text-sm font-semibold
              transition-colors duration-150 focus:outline-none focus:ring-2
              focus:ring-blue-400 focus:ring-offset-2
              disabled:opacity-50 disabled:cursor-not-allowed
              ${selected === n
                ? "bg-blue-600 border-blue-600 text-white"
                : "bg-white border-gray-300 text-gray-700 hover:bg-gray-50"}
            `}
          >
            {n}
          </button>
        ))}
      </div>
      <div className="flex justify-between text-xs text-gray-400">
        <span>Low</span>
        <span>High</span>
      </div>
    </div>
  );
}

// --- Choice (options from backend) -------------------------------------------

function ChoiceInput({
  inputId,
  options,
  value,
  onChange,
  disabled,
}: Omit<AnswerInputProps, "question"> & { options: string[] }) {
  if (options.length === 0) {
    return (
      <p className="text-sm text-gray-400 italic">No options available.</p>
    );
  }

  return (
    <div role="group" aria-labelledby={inputId} className="space-y-2">
      {options.map((opt) => (
        <button
          key={opt}
          type="button"
          disabled={disabled}
          onClick={() => onChange(opt)}
          aria-pressed={value === opt}
          className={`
            w-full rounded-lg border px-4 py-3 text-left text-sm font-medium
            transition-colors duration-150 focus:outline-none focus:ring-2
            focus:ring-blue-400 focus:ring-offset-2
            disabled:opacity-50 disabled:cursor-not-allowed
            ${value === opt
              ? "bg-blue-600 border-blue-600 text-white"
              : "bg-white border-gray-300 text-gray-700 hover:bg-gray-50"}
          `}
        >
          {opt}
        </button>
      ))}
    </div>
  );
}

// --- Numeric ------------------------------------------------------------------

function NumericInput({
  inputId,
  value,
  onChange,
  disabled,
  errorId,
}: Omit<AnswerInputProps, "question">) {
  return (
    <input
      id={inputId}
      type="number"
      value={value}
      disabled={disabled}
      onChange={(e) => onChange(e.target.value)}
      aria-describedby={errorId}
      aria-invalid={!!errorId}
      className="block w-full rounded-lg border border-gray-300 px-3 py-2.5
        text-sm text-gray-900 placeholder:text-gray-400
        focus:outline-none focus:ring-2 focus:ring-blue-300 focus:border-blue-400
        disabled:opacity-50 disabled:bg-gray-100"
      placeholder="Enter a number"
    />
  );
}

// --- Text ---------------------------------------------------------------------

function TextInput({
  inputId,
  value,
  onChange,
  disabled,
  errorId,
}: Omit<AnswerInputProps, "question">) {
  return (
    <textarea
      id={inputId}
      value={value}
      disabled={disabled}
      onChange={(e) => onChange(e.target.value)}
      aria-describedby={errorId}
      aria-invalid={!!errorId}
      rows={3}
      className="block w-full rounded-lg border border-gray-300 px-3 py-2.5
        text-sm text-gray-900 placeholder:text-gray-400 resize-none
        focus:outline-none focus:ring-2 focus:ring-blue-300 focus:border-blue-400
        disabled:opacity-50 disabled:bg-gray-100"
      placeholder="Type your answer here�"
    />
  );
}
