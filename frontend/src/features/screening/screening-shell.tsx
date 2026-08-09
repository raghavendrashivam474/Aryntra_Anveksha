/**
 * screening-shell.tsx
 * Owns the step router for the entire screening workflow.
 * Wraps everything in ScreeningProvider.
 *
 * Steps:
 *   patient-entry  ? PatientEntry
 *   introduction   ? ScreeningIntroduction
 *   questionnaire  ? Questionnaire
 *   review         ? ReviewSubmit
 *   processing     ? ProcessingState
 *   complete       ? ScreeningComplete
 */
"use client";

import React from "react";
import { ScreeningProvider, useScreeningContext } from "./screening-context";
import {
  PatientEntry,
  ScreeningIntroduction,
  Questionnaire,
  ReviewSubmit,
  ProcessingState,
  ScreeningComplete,
} from "./components";

function ScreeningRouter() {
  const { step } = useScreeningContext();

  switch (step) {
    case "patient-entry":
      return <PatientEntry />;
    case "introduction":
      return <ScreeningIntroduction />;
    case "questionnaire":
      return <Questionnaire />;
    case "review":
      return <ReviewSubmit />;
    case "processing":
      return <ProcessingState />;
    case "complete":
      return <ScreeningComplete />;
    default:
      return <PatientEntry />;
  }
}

export function ScreeningShell() {
  return (
    <ScreeningProvider>
      <ScreeningRouter />
    </ScreeningProvider>
  );
}
