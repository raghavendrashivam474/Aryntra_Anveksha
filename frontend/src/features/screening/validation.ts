/**
 * screening/validation.ts
 * Frontend validation for patient entry and response inputs.
 * Backend remains authoritative � this improves UX only.
 */

import type { PatientCreateRequest } from "@/types";
import type { AnswerType } from "@/types/enums";
import type { FieldError } from "./types";

// --- Patient Form -------------------------------------------------------------

export function validatePatientForm(
  data: Partial<PatientCreateRequest>
): FieldError[] {
  const errors: FieldError[] = [];

  if (!data.full_name || data.full_name.trim().length === 0) {
    errors.push({ field: "full_name", message: "Full name is required." });
  } else if (data.full_name.trim().length < 2) {
    errors.push({ field: "full_name", message: "Full name must be at least 2 characters." });
  }

  if (data.age === undefined || data.age === null || String(data.age) === "") {
    errors.push({ field: "age", message: "Age is required." });
  } else if (isNaN(Number(data.age)) || Number(data.age) < 1 || Number(data.age) > 120) {
    errors.push({ field: "age", message: "Age must be a valid number between 1 and 120." });
  }

  if (!data.gender) {
    errors.push({ field: "gender", message: "Gender is required." });
  }

  if (data.email && data.email.trim().length > 0) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(data.email.trim())) {
      errors.push({ field: "email", message: "Please enter a valid email address." });
    }
  }

  return errors;
}

// --- Answer Validation --------------------------------------------------------

export function validateAnswer(
  value: string,
  answerType: AnswerType,
  required: boolean
): string | null {
  if (required && (!value || value.trim() === "")) {
    return "This question requires an answer.";
  }

  if (!value || value.trim() === "") return null;

  switch (answerType) {
    case "numeric":
      if (isNaN(Number(value))) return "Please enter a valid number.";
      break;
    case "scale":
      const num = Number(value);
      if (isNaN(num) || num < 1 || num > 10)
        return "Please select a value between 1 and 10.";
      break;
    case "yes_no":
      if (value !== "yes" && value !== "no")
        return "Please select yes or no.";
      break;
  }

  return null;
}
