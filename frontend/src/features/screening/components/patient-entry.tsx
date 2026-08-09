/**
 * patient-entry.tsx
 * M9.2.1 � Collects patient information and creates the patient + session.
 */
"use client";

import React, { useState } from "react";
import { useCreatePatient } from "@/hooks/use-patient";
import { useCreateScreening } from "@/hooks/use-screening";
import { validatePatientForm } from "../validation";
import { useScreeningContext } from "../screening-context";
import type { PatientCreateRequest } from "@/types";
import type { Gender } from "@/types/enums";
import type { FieldError } from "../types";

export function PatientEntry() {
  const { setPatient, setSession, setStep } = useScreeningContext();
  const createPatient = useCreatePatient();
  const createScreening = useCreateScreening();

  const [form, setForm] = useState<Partial<PatientCreateRequest>>({
    full_name: "",
    age: undefined,
    gender: undefined,
    phone_number: "",
    email: "",
  });

  const [fieldErrors, setFieldErrors] = useState<FieldError[]>([]);
  const [apiError, setApiError] = useState<string | null>(null);

  const isSubmitting = createPatient.isPending || createScreening.isPending;

  function getFieldError(field: string): string | undefined {
    return fieldErrors.find((e) => e.field === field)?.message;
  }

  function handleChange(
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>
  ) {
    const { name, value } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: name === "age" ? (value === "" ? undefined : Number(value)) : value,
    }));
    // Clear field error on change
    setFieldErrors((prev) => prev.filter((e) => e.field !== name));
    setApiError(null);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();

    const errors = validatePatientForm(form);
    if (errors.length > 0) {
      setFieldErrors(errors);
      return;
    }

    setApiError(null);

    try {
      const patient = await createPatient.mutateAsync({
        full_name: form.full_name!.trim(),
        age: Number(form.age),
        gender: form.gender as Gender,
        phone_number: form.phone_number?.trim() || null,
        email: form.email?.trim() || null,
      });

      const session = await createScreening.mutateAsync({
        patient_id: patient.id,
      });

      setPatient(patient);
      setSession(session);
      setStep("introduction");
    } catch {
      setApiError("Unable to save patient information. Please try again.");
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md">
        {/* Header */}
        <div className="mb-8 text-center">
          <h1 className="text-2xl font-semibold text-gray-900">
            Patient Information
          </h1>
          <p className="mt-2 text-sm text-gray-500">
            Enter the patient details to begin the screening.
          </p>
        </div>

        <form
          onSubmit={handleSubmit}
          noValidate
          aria-label="Patient information form"
          className="bg-white rounded-xl shadow-sm border border-gray-200 p-8 space-y-6"
        >
          {/* API Error */}
          {apiError && (
            <div
              role="alert"
              className="rounded-lg bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700"
            >
              {apiError}
            </div>
          )}

          {/* Full Name */}
          <div className="space-y-1">
            <label
              htmlFor="full_name"
              className="block text-sm font-medium text-gray-700"
            >
              Full Name <span aria-hidden="true" className="text-red-500">*</span>
            </label>
            <input
              id="full_name"
              name="full_name"
              type="text"
              autoComplete="name"
              required
              value={form.full_name ?? ""}
              onChange={handleChange}
              aria-describedby={getFieldError("full_name") ? "full_name-error" : undefined}
              aria-invalid={!!getFieldError("full_name")}
              className={`
                block w-full rounded-lg border px-3 py-2.5 text-sm text-gray-900
                placeholder:text-gray-400 focus:outline-none focus:ring-2
                ${getFieldError("full_name")
                  ? "border-red-400 focus:ring-red-300"
                  : "border-gray-300 focus:ring-blue-300 focus:border-blue-400"}
              `}
              placeholder="e.g. Priya Sharma"
            />
            {getFieldError("full_name") && (
              <p id="full_name-error" role="alert" className="text-xs text-red-600 mt-1">
                {getFieldError("full_name")}
              </p>
            )}
          </div>

          {/* Age */}
          <div className="space-y-1">
            <label
              htmlFor="age"
              className="block text-sm font-medium text-gray-700"
            >
              Age <span aria-hidden="true" className="text-red-500">*</span>
            </label>
            <input
              id="age"
              name="age"
              type="number"
              min="1"
              max="120"
              required
              value={form.age ?? ""}
              onChange={handleChange}
              aria-describedby={getFieldError("age") ? "age-error" : undefined}
              aria-invalid={!!getFieldError("age")}
              className={`
                block w-full rounded-lg border px-3 py-2.5 text-sm text-gray-900
                placeholder:text-gray-400 focus:outline-none focus:ring-2
                ${getFieldError("age")
                  ? "border-red-400 focus:ring-red-300"
                  : "border-gray-300 focus:ring-blue-300 focus:border-blue-400"}
              `}
              placeholder="e.g. 42"
            />
            {getFieldError("age") && (
              <p id="age-error" role="alert" className="text-xs text-red-600 mt-1">
                {getFieldError("age")}
              </p>
            )}
          </div>

          {/* Gender */}
          <div className="space-y-1">
            <label
              htmlFor="gender"
              className="block text-sm font-medium text-gray-700"
            >
              Gender <span aria-hidden="true" className="text-red-500">*</span>
            </label>
            <select
              id="gender"
              name="gender"
              required
              value={form.gender ?? ""}
              onChange={handleChange}
              aria-describedby={getFieldError("gender") ? "gender-error" : undefined}
              aria-invalid={!!getFieldError("gender")}
              className={`
                block w-full rounded-lg border px-3 py-2.5 text-sm text-gray-900
                bg-white focus:outline-none focus:ring-2
                ${getFieldError("gender")
                  ? "border-red-400 focus:ring-red-300"
                  : "border-gray-300 focus:ring-blue-300 focus:border-blue-400"}
              `}
            >
              <option value="" disabled>Select gender</option>
              <option value="male">Male</option>
              <option value="female">Female</option>
              <option value="other">Other</option>
              <option value="prefer_not_to_say">Prefer not to say</option>
            </select>
            {getFieldError("gender") && (
              <p id="gender-error" role="alert" className="text-xs text-red-600 mt-1">
                {getFieldError("gender")}
              </p>
            )}
          </div>

          {/* Phone � optional */}
          <div className="space-y-1">
            <label
              htmlFor="phone_number"
              className="block text-sm font-medium text-gray-700"
            >
              Phone Number{" "}
              <span className="text-gray-400 font-normal">(optional)</span>
            </label>
            <input
              id="phone_number"
              name="phone_number"
              type="tel"
              autoComplete="tel"
              value={form.phone_number ?? ""}
              onChange={handleChange}
              className="block w-full rounded-lg border border-gray-300 px-3 py-2.5
                text-sm text-gray-900 placeholder:text-gray-400
                focus:outline-none focus:ring-2 focus:ring-blue-300 focus:border-blue-400"
              placeholder="e.g. +91 98765 43210"
            />
          </div>

          {/* Email � optional */}
          <div className="space-y-1">
            <label
              htmlFor="email"
              className="block text-sm font-medium text-gray-700"
            >
              Email{" "}
              <span className="text-gray-400 font-normal">(optional)</span>
            </label>
            <input
              id="email"
              name="email"
              type="email"
              autoComplete="email"
              value={form.email ?? ""}
              onChange={handleChange}
              aria-describedby={getFieldError("email") ? "email-error" : undefined}
              aria-invalid={!!getFieldError("email")}
              className={`
                block w-full rounded-lg border px-3 py-2.5 text-sm text-gray-900
                placeholder:text-gray-400 focus:outline-none focus:ring-2
                ${getFieldError("email")
                  ? "border-red-400 focus:ring-red-300"
                  : "border-gray-300 focus:ring-blue-300 focus:border-blue-400"}
              `}
              placeholder="e.g. priya@example.com"
            />
            {getFieldError("email") && (
              <p id="email-error" role="alert" className="text-xs text-red-600 mt-1">
                {getFieldError("email")}
              </p>
            )}
          </div>

          {/* Submit */}
          <button
            type="submit"
            disabled={isSubmitting}
            aria-busy={isSubmitting}
            className="w-full rounded-lg bg-blue-600 px-4 py-3 text-sm font-semibold
              text-white shadow-sm hover:bg-blue-700 focus:outline-none focus:ring-2
              focus:ring-blue-500 focus:ring-offset-2
              disabled:opacity-60 disabled:cursor-not-allowed
              transition-colors duration-150"
          >
            {isSubmitting ? "Saving�" : "Continue"}
          </button>

          <p className="text-center text-xs text-gray-400">
            <span aria-hidden="true">*</span> Required fields
          </p>
        </form>
      </div>
    </div>
  );
}
