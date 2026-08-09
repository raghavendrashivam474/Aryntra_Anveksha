/**
 * client.ts
 *
 * Central Axios HTTP client for all Anveksha API calls.
 *
 * Architecture:
 *   UI Component
 *       ↓
 *   Feature Hook (useQuery / useMutation)
 *       ↓
 *   API module (screening.ts, patient.ts, etc.)
 *       ↓
 *   This client  ← you are here
 *       ↓
 *   Anveksha FastAPI backend (port 8000)
 *
 * Rules:
 *   - Never call axios.create() anywhere else
 *   - Never hardcode URLs in components
 *   - Never call fetch() directly in components
 *   - All error normalisation happens in the interceptor below
 */

import axios, { AxiosError, AxiosInstance } from "axios";
import { env } from "@/lib/config";
import type { ApiError } from "@/types";

// ---------------------------------------------------------------------------
// Create the single shared Axios instance
// ---------------------------------------------------------------------------
export const apiClient: AxiosInstance = axios.create({
  baseURL: env.apiBaseUrl,
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },
  timeout: 30_000, // 30 seconds - AI endpoints may take longer
});

// ---------------------------------------------------------------------------
// Request interceptor
// Add auth headers here when M9 authentication is implemented
// ---------------------------------------------------------------------------
apiClient.interceptors.request.use(
  (config) => {
    // M9 auth: attach Bearer token here
    // const token = getAuthToken();
    // if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
  },
  (error) => Promise.reject(error)
);

// ---------------------------------------------------------------------------
// Response interceptor
// Normalise all errors into a consistent ApiError shape
// ---------------------------------------------------------------------------
apiClient.interceptors.response.use(
  // Success: pass through unchanged
  (response) => response,

  // Error: normalise into ApiError
  (error: AxiosError) => {
    const apiError: ApiError = {
      detail: "An unexpected error occurred. Please try again.",
    };

    if (error.response) {
      // Server responded with an error status (4xx, 5xx)
      const data = error.response.data as Partial<ApiError>;
      apiError.detail = data?.detail ?? `Server error: ${error.response.status}`;
    } else if (error.request) {
      // Request was made but no response received
      apiError.detail =
        "Unable to reach the Anveksha server. " +
        "Please check that the backend is running on port 8000.";
    } else {
      // Error setting up the request
      apiError.detail = error.message ?? "Request configuration error.";
    }

    // Attach the normalised error to the AxiosError so callers can read it
    return Promise.reject(apiError);
  }
);

// ---------------------------------------------------------------------------
// Helper: extract error message from any thrown value
// Use this in catch blocks throughout the application
// ---------------------------------------------------------------------------
export function extractErrorMessage(error: unknown): string {
  if (typeof error === "object" && error !== null && "detail" in error) {
    return (error as ApiError).detail;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "An unexpected error occurred.";
}
