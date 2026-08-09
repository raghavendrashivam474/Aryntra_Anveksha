/**
 * use-patient.ts
 * React Query hooks for patient operations.
 */
"use client";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getPatient, createPatient } from "@/lib/api";
import type { PatientCreateRequest } from "@/types";

export function usePatient(patientId: string | null) {
  return useQuery({
    queryKey:  ["patient", patientId],
    queryFn:   () => getPatient(patientId!),
    enabled:   !!patientId,
  });
}

export function useCreatePatient() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (payload: PatientCreateRequest) => createPatient(payload),
    onSuccess: (patient) => {
      // Cache the new patient immediately
      queryClient.setQueryData(["patient", patient.id], patient);
    },
  });
}
