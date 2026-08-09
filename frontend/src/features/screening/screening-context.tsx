/**
 * screening-context.tsx
 * Holds the full screening workflow state.
 * Wraps the screening page so all child components share one state.
 */
"use client";

import React, { createContext, useContext, useState, useCallback } from "react";
import type { Patient, ScreeningSession } from "@/types";
import type { ScreeningStep, AnswerMap, LocalAnswer } from "./types";

interface ScreeningContextValue {
  // Current workflow step
  step: ScreeningStep;
  setStep: (step: ScreeningStep) => void;

  // Patient created in M9.2.1
  patient: Patient | null;
  setPatient: (patient: Patient) => void;

  // Screening session created in M9.2.1
  session: ScreeningSession | null;
  setSession: (session: ScreeningSession) => void;

  // Local answer state
  answers: AnswerMap;
  setAnswer: (questionId: string, value: string) => void;
  markPersisted: (questionId: string) => void;
  markError: (questionId: string, error: string) => void;
  clearError: (questionId: string) => void;

  // Current question index
  currentIndex: number;
  setCurrentIndex: (index: number) => void;

  // Completion result session id for handoff to M9.3
  completedSessionId: string | null;
  setCompletedSessionId: (id: string) => void;
}

const ScreeningContext = createContext<ScreeningContextValue | null>(null);

export function ScreeningProvider({ children }: { children: React.ReactNode }) {
  const [step, setStep] = useState<ScreeningStep>("patient-entry");
  const [patient, setPatient] = useState<Patient | null>(null);
  const [session, setSession] = useState<ScreeningSession | null>(null);
  const [answers, setAnswers] = useState<AnswerMap>({});
  const [currentIndex, setCurrentIndex] = useState(0);
  const [completedSessionId, setCompletedSessionId] = useState<string | null>(null);

  const setAnswer = useCallback((questionId: string, value: string) => {
    setAnswers((prev) => ({
      ...prev,
      [questionId]: {
        questionId,
        value,
        persisted: false,
        error: null,
      } satisfies LocalAnswer,
    }));
  }, []);

  const markPersisted = useCallback((questionId: string) => {
    setAnswers((prev) => ({
      ...prev,
      [questionId]: { ...prev[questionId], persisted: true, error: null },
    }));
  }, []);

  const markError = useCallback((questionId: string, error: string) => {
    setAnswers((prev) => ({
      ...prev,
      [questionId]: { ...prev[questionId], persisted: false, error },
    }));
  }, []);

  const clearError = useCallback((questionId: string) => {
    setAnswers((prev) => ({
      ...prev,
      [questionId]: { ...prev[questionId], error: null },
    }));
  }, []);

  return (
    <ScreeningContext.Provider
      value={{
        step, setStep,
        patient, setPatient,
        session, setSession,
        answers, setAnswer, markPersisted, markError, clearError,
        currentIndex, setCurrentIndex,
        completedSessionId, setCompletedSessionId,
      }}
    >
      {children}
    </ScreeningContext.Provider>
  );
}

export function useScreeningContext(): ScreeningContextValue {
  const ctx = useContext(ScreeningContext);
  if (!ctx) throw new Error("useScreeningContext must be used inside ScreeningProvider");
  return ctx;
}
