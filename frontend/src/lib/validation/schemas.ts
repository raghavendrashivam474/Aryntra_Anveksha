/**
 * schemas.ts
 *
 * Zod validation schemas for frontend forms.
 *
 * These validate user INPUT before sending to the backend.
 * The backend performs its own independent validation.
 * These schemas exist purely for UX — to show helpful error
 * messages before an API call is even made.
 */
import { z } from "zod";

// ---------------------------------------------------------------------------
// Patient creation form
// Mirrors: PatientCreateSchema (backend/schemas/patient.py)
// ---------------------------------------------------------------------------
export const patientCreateSchema = z.object({
  full_name: z
    .string()
    .min(1, "Full name is required")
    .max(200, "Name must be 200 characters or fewer")
    .trim(),

  age: z
    .number({ invalid_type_error: "Age must be a number" })
    .int("Age must be a whole number")
    .min(0, "Age cannot be negative")
    .max(150, "Please enter a valid age"),

  gender: z.enum(
    ["male", "female", "other", "prefer_not_to_say"],
    { required_error: "Please select a gender" }
  ),

  phone_number: z
    .string()
    .max(20, "Phone number is too long")
    .optional()
    .nullable(),

  email: z
    .string()
    .email("Please enter a valid email address")
    .optional()
    .nullable()
    .or(z.literal("")),
});

export type PatientCreateFormValues = z.infer<typeof patientCreateSchema>;

// ---------------------------------------------------------------------------
// Response submission
// Mirrors: PatientResponseCreateSchema (backend/schemas/response.py)
// ---------------------------------------------------------------------------
export const submitResponseSchema = z.object({
  session_id: z.string().min(1),
  question_id: z.string().min(1),
  answer: z.string().min(1, "Please provide an answer"),
});

export type SubmitResponseFormValues = z.infer<typeof submitResponseSchema>;
