"use client";

import React, { useState } from "react";
import { Shield, User, ArrowRight } from "lucide-react";
import { useCreatePatient } from "@/hooks/use-patient";
import { useCreateScreening } from "@/hooks/use-screening";
import { validatePatientForm } from "../validation";
import { useScreeningContext } from "../screening-context";
import type { PatientCreateRequest } from "@/types";
import type { Gender } from "@/types/enums";
import type { FieldError } from "../types";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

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

  const [consent, setConsent] = useState(true);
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
    setFieldErrors((prev) => prev.filter((e) => e.field !== name));
    setApiError(null);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();

    if (!consent) {
      setApiError("Consent is required to proceed with the screening.");
      return;
    }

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
    <div className="max-w-xl mx-auto py-4 animate-in fade-in duration-300">
      {/* Stepper Header */}
      <div className="flex items-center justify-center gap-2 mb-8 text-xs font-medium text-muted-foreground">
        <span className="flex items-center gap-1.5 text-primary font-semibold bg-primary/10 px-3 py-1 rounded-full">
          <User className="w-3.5 h-3.5" /> 1. Profile & Consent
        </span>
        <span>-</span>
        <span>2. Screening</span>
        <span>-</span>
        <span>3. Review</span>
        <span>-</span>
        <span>4. Assessment</span>
      </div>

      <Card className="p-6 sm:p-8 shadow-sm border-border/80">
        <div className="text-center mb-6">
          <h1 className="text-h2 font-bold text-foreground">Tell us about yourself</h1>
          <p className="text-body-sm text-muted-foreground mt-1">
            This helps us personalize your screening experience.
          </p>
        </div>

        <form onSubmit={handleSubmit} noValidate className="space-y-5">
          {apiError && (
            <div role="alert" className="rounded-xl bg-danger-muted border border-danger/30 p-3.5 text-body-sm text-red-700">
              {apiError}
            </div>
          )}

          <div>
            <label htmlFor="full_name" className="block text-label font-medium text-foreground mb-1.5">
              Full Name <span className="text-danger">*</span>
            </label>
            <input
              id="full_name"
              name="full_name"
              type="text"
              required
              value={form.full_name ?? ""}
              onChange={handleChange}
              placeholder="e.g. Priya Sharma"
              className="w-full h-11 px-3.5 rounded-lg border border-input bg-surface text-body focus:ring-2 focus:ring-primary focus:border-primary outline-none transition-all"
            />
            {getFieldError("full_name") && (
              <p className="text-caption text-danger mt-1">{getFieldError("full_name")}</p>
            )}
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label htmlFor="age" className="block text-label font-medium text-foreground mb-1.5">
                Age <span className="text-danger">*</span>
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
                placeholder="e.g. 34"
                className="w-full h-11 px-3.5 rounded-lg border border-input bg-surface text-body focus:ring-2 focus:ring-primary focus:border-primary outline-none transition-all"
              />
              {getFieldError("age") && (
                <p className="text-caption text-danger mt-1">{getFieldError("age")}</p>
              )}
            </div>

            <div>
              <label htmlFor="gender" className="block text-label font-medium text-foreground mb-1.5">
                Gender <span className="text-danger">*</span>
              </label>
              <select
                id="gender"
                name="gender"
                required
                value={form.gender ?? ""}
                onChange={handleChange}
                className="w-full h-11 px-3.5 rounded-lg border border-input bg-surface text-body focus:ring-2 focus:ring-primary focus:border-primary outline-none transition-all"
              >
                <option value="" disabled>Select</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
                <option value="prefer_not_to_say">Prefer not to say</option>
              </select>
              {getFieldError("gender") && (
                <p className="text-caption text-danger mt-1">{getFieldError("gender")}</p>
              )}
            </div>
          </div>

          <div>
            <label htmlFor="email" className="block text-label font-medium text-foreground mb-1.5">
              Email <span className="text-muted-foreground font-normal">(optional)</span>
            </label>
            <input
              id="email"
              name="email"
              type="email"
              value={form.email ?? ""}
              onChange={handleChange}
              placeholder="e.g. priya@example.com"
              className="w-full h-11 px-3.5 rounded-lg border border-input bg-surface text-body focus:ring-2 focus:ring-primary focus:border-primary outline-none transition-all"
            />
            {getFieldError("email") && (
              <p className="text-caption text-danger mt-1">{getFieldError("email")}</p>
            )}
          </div>

          <div>
            <label htmlFor="phone_number" className="block text-label font-medium text-foreground mb-1.5">
              Phone Number <span className="text-muted-foreground font-normal">(optional)</span>
            </label>
            <input
              id="phone_number"
              name="phone_number"
              type="tel"
              value={form.phone_number ?? ""}
              onChange={handleChange}
              placeholder="e.g. +91 98765 43210"
              className="w-full h-11 px-3.5 rounded-lg border border-input bg-surface text-body focus:ring-2 focus:ring-primary focus:border-primary outline-none transition-all"
            />
          </div>

          <div className="pt-2">
            <label className="flex items-start gap-3 p-3.5 rounded-xl bg-muted/50 border border-border cursor-pointer hover:bg-muted/80 transition-colors">
              <input
                type="checkbox"
                checked={consent}
                onChange={(e) => setConsent(e.target.checked)}
                className="mt-0.5 h-4 w-4 rounded border-input text-primary focus:ring-primary shrink-0"
              />
              <span className="text-caption text-muted-foreground leading-relaxed">
                I consent to the collection and processing of my health information for preventive health screening purposes under secure privacy protocols.
              </span>
            </label>
          </div>

          <Button
            type="submit"
            size="lg"
            loading={isSubmitting}
            className="w-full rounded-full h-12 text-body font-medium shadow-sm mt-4"
          >
            Continue to Screening
            <ArrowRight className="w-4 h-4 ml-1" />
          </Button>

          <div className="flex items-center justify-center gap-1.5 text-caption text-muted-foreground pt-1">
            <Shield className="w-3.5 h-3.5 text-brand-green" />
            Your privacy is protected. Data is end-to-end encrypted.
          </div>
        </form>
      </Card>
    </div>
  );
}