"use client";

import React from "react";
import { Check } from "lucide-react";
import type { ScreeningQuestion } from "@/types";
import type { AnswerType } from "@/types/enums";
import { cn } from "@/lib/utils/cn";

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

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-h3 font-bold text-foreground leading-snug">
          {question.question}
        </h2>
        <p className="text-caption text-muted-foreground mt-1">
          {question.answer_type === "choice" || question.answer_type === "yes_no" 
            ? "Choose one option" 
            : question.answer_type === "scale" 
            ? "Select a rating from 1 to 10" 
            : "Provide your response below"}
        </p>
        {error && (
          <p role="alert" className="mt-2 text-caption font-medium text-danger">
            {error}
          </p>
        )}
      </div>

      <AnswerInput
        question={question}
        value={value}
        onChange={onChange}
        disabled={disabled}
        inputId={inputId}
      />
    </div>
  );
}

interface AnswerInputProps {
  question: ScreeningQuestion;
  value: string;
  onChange: (value: string) => void;
  disabled: boolean;
  inputId: string;
}

function AnswerInput({ question, value, onChange, disabled, inputId }: AnswerInputProps) {
  switch (question.answer_type as AnswerType) {
    case "yes_no":
      return (
        <div className="grid grid-cols-2 gap-3">
          {[
            { label: "Yes", val: "yes" },
            { label: "No", val: "no" }
          ].map((item) => {
            const isSelected = value === item.val;
            return (
              <button
                key={item.val}
                type="button"
                disabled={disabled}
                onClick={() => onChange(item.val)}
                className={cn(
                  "flex items-center justify-between p-4 rounded-xl border text-left font-medium transition-all",
                  isSelected
                    ? "border-primary bg-primary/5 text-primary shadow-sm ring-1 ring-primary"
                    : "border-border bg-white text-foreground hover:border-primary/50 hover:bg-muted/30"
                )}
              >
                <span>{item.label}</span>
                <div className={cn(
                  "w-5 h-5 rounded-full border flex items-center justify-center transition-all",
                  isSelected ? "bg-primary border-primary text-white" : "border-muted-foreground/40"
                )}>
                  {isSelected && <Check className="w-3.5 h-3.5 stroke-[3]" />}
                </div>
              </button>
            );
          })}
        </div>
      );

    case "choice":
      const options = question.options ?? [];
      return (
        <div className="space-y-3">
          {options.map((opt) => {
            const isSelected = value === opt;
            return (
              <button
                key={opt}
                type="button"
                disabled={disabled}
                onClick={() => onChange(opt)}
                className={cn(
                  "w-full flex items-center justify-between p-4 rounded-xl border text-left font-medium transition-all",
                  isSelected
                    ? "border-primary bg-primary/5 text-primary shadow-sm ring-1 ring-primary"
                    : "border-border bg-white text-foreground hover:border-primary/50 hover:bg-muted/30"
                )}
              >
                <span className="text-body-sm">{opt}</span>
                <div className={cn(
                  "w-5 h-5 rounded-full border flex items-center justify-center transition-all shrink-0 ml-3",
                  isSelected ? "bg-primary border-primary text-white" : "border-muted-foreground/40"
                )}>
                  {isSelected && <Check className="w-3.5 h-3.5 stroke-[3]" />}
                </div>
              </button>
            );
          })}
        </div>
      );

    case "scale":
      const numValue = Number(value);
      return (
        <div className="space-y-3">
          <div className="grid grid-cols-5 sm:grid-cols-10 gap-2">
            {Array.from({ length: 10 }, (_, i) => i + 1).map((n) => {
              const isSelected = numValue === n;
              return (
                <button
                  key={n}
                  type="button"
                  disabled={disabled}
                  onClick={() => onChange(String(n))}
                  className={cn(
                    "h-12 rounded-xl border font-semibold text-body flex items-center justify-center transition-all",
                    isSelected
                      ? "border-primary bg-primary text-primary-foreground shadow-md"
                      : "border-border bg-white text-foreground hover:border-primary/50 hover:bg-muted/30"
                  )}
                >
                  {n}
                </button>
              );
            })}
          </div>
          <div className="flex justify-between text-caption text-muted-foreground px-1">
            <span>1 - Lowest</span>
            <span>10 - Highest</span>
          </div>
        </div>
      );

    case "numeric":
      return (
        <input
          id={inputId}
          type="number"
          value={value}
          disabled={disabled}
          onChange={(e) => onChange(e.target.value)}
          placeholder="Enter numerical value"
          className="w-full h-12 px-4 rounded-xl border border-input bg-surface text-body focus:ring-2 focus:ring-primary focus:border-primary outline-none transition-all"
        />
      );

    case "text":
    default:
      return (
        <textarea
          id={inputId}
          value={value}
          disabled={disabled}
          onChange={(e) => onChange(e.target.value)}
          placeholder="Type your response..."
          rows={3}
          className="w-full p-4 rounded-xl border border-input bg-surface text-body focus:ring-2 focus:ring-primary focus:border-primary outline-none transition-all resize-none"
        />
      );
  }
}
