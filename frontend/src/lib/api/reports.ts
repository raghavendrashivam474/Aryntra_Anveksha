/**
 * reports.ts
 *
 * API functions for Report generation and export.
 *
 * Endpoints:
 *   GET /reports/{id}         -> full JSON report
 *   GET /reports/{id}/pdf     -> PDF blob download
 *   GET /reports/{id}/csv     -> CSV string download
 *   GET /reports/{id}/summary -> lightweight report preview
 */
import { apiClient } from "./client";

export async function getReport(screeningId: string): Promise<unknown> {
  const { data } = await apiClient.get(`/reports/${screeningId}`);
  return data;
}

export async function getReportSummary(screeningId: string): Promise<unknown> {
  const { data } = await apiClient.get(`/reports/${screeningId}/summary`);
  return data;
}

/**
 * Download PDF report as a Blob.
 * Usage: const url = URL.createObjectURL(blob);
 */
export async function downloadReportPdf(screeningId: string): Promise<Blob> {
  const { data } = await apiClient.get(`/reports/${screeningId}/pdf`, {
    responseType: "blob",
  });
  return data as Blob;
}

/**
 * Download CSV report as a string.
 */
export async function downloadReportCsv(screeningId: string): Promise<string> {
  const { data } = await apiClient.get<string>(`/reports/${screeningId}/csv`, {
    responseType: "text",
  });
  return data;
}
