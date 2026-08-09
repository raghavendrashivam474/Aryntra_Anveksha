/**
 * API layer barrel export.
 *
 * Import API functions like:
 *   import { createPatient, getPatient } from "@/lib/api";
 *   import { getQuestions, submitResponse } from "@/lib/api";
 */
export { apiClient, extractErrorMessage } from "./client";
export * from "./health";
export * from "./patient";
export * from "./screening";
export * from "./dashboard";
export * from "./reports";
export * from "./audit";
