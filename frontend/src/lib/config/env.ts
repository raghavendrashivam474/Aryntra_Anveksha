/**
 * env.ts
 *
 * Single source of truth for all environment variables in the frontend.
 *
 * Rule: No other file should read process.env directly.
 *       Import from here instead.
 *
 * All NEXT_PUBLIC_ variables are safe to use in browser code.
 */

function optionalEnv(key: string, fallback: string): string {
  return process.env[key] ?? fallback;
}

export const env = {
  /**
   * Base URL for the Anveksha FastAPI backend.
   * Example: http://localhost:8000
   */
  apiBaseUrl: optionalEnv(
    "NEXT_PUBLIC_API_BASE_URL",
    "http://localhost:8000"
  ),

  /**
   * Application display name.
   */
  appName: optionalEnv(
    "NEXT_PUBLIC_APP_NAME",
    "Aryntra Anveksha"
  ),

  /**
   * Application version string.
   */
  appVersion: optionalEnv(
    "NEXT_PUBLIC_APP_VERSION",
    "0.9.0"
  ),

  /**
   * Current environment name.
   */
  appEnv: optionalEnv(
    "NEXT_PUBLIC_APP_ENV",
    "development"
  ),

  /**
   * True when running in development mode.
   */
  isDevelopment: process.env.NODE_ENV === "development",

  /**
   * True when running in production mode.
   */
  isProduction: process.env.NODE_ENV === "production",
} as const;