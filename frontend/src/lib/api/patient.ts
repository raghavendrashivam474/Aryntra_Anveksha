/**
 * patient.ts
 *
 * API functions for the Patient resource.
 *
 * Endpoints:
 *   POST /patients        -> create a new patient
 *   GET  /patients/{id}  -> retrieve a patient by ID
 */
import { apiClient } from "./client";
import type { Patient, PatientCreateRequest } from "@/types";

/**
 * Create a new patient record.
 * Maps to: POST /patients
 */
export async function createPatient(
  payload: PatientCreateRequest
): Promise<Patient> {
  const { data } = await apiClient.post<Patient>("/patients", payload);
  return data;
}

/**
 * Retrieve a patient by their ID.
 * Maps to: GET /patients/{patient_id}
 */
export async function getPatient(patientId: string): Promise<Patient> {
  const { data } = await apiClient.get<Patient>(`/patients/${patientId}`);
  return data;
}
