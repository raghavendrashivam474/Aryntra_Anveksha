/**
 * format.ts
 *
 * Display formatting utilities for Anveksha UI.
 *
 * Rules:
 *   - These functions format data FOR DISPLAY only
 *   - They do NOT compute risk, scores, or clinical values
 *   - The backend is the source of truth for all clinical values
 */
import type { RiskLevel, Gender, SessionStatus, RecommendationPriority } from "@/types";

// ---------------------------------------------------------------------------
// Date formatting
// ---------------------------------------------------------------------------

/**
 * Format an ISO 8601 date string for display.
 * Example: "2024-01-15T10:30:00" -> "15 Jan 2024, 10:30"
 */
export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "—";
  try {
    return new Intl.DateTimeFormat("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    }).format(new Date(iso));
  } catch {
    return iso;
  }
}

/**
 * Format an ISO date string to date only (no time).
 * Example: "2024-01-15T10:30:00" -> "15 Jan 2024"
 */
export function formatDateOnly(iso: string | null | undefined): string {
  if (!iso) return "—";
  try {
    return new Intl.DateTimeFormat("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    }).format(new Date(iso));
  } catch {
    return iso;
  }
}

/**
 * Format duration between two ISO dates.
 * Example: "5 minutes", "1 hour 23 minutes"
 */
export function formatDuration(
  startIso: string | null | undefined,
  endIso: string | null | undefined
): string {
  if (!startIso || !endIso) return "—";
  try {
    const diffMs = new Date(endIso).getTime() - new Date(startIso).getTime();
    const minutes = Math.floor(diffMs / 60_000);
    const hours = Math.floor(minutes / 60);
    const remainingMinutes = minutes % 60;
    if (hours > 0) return `${hours}h ${remainingMinutes}m`;
    if (minutes > 0) return `${minutes} min`;
    return "< 1 min";
  } catch {
    return "—";
  }
}

// ---------------------------------------------------------------------------
// Risk level formatting
// ---------------------------------------------------------------------------

/**
 * Format a RiskLevel enum value for display.
 */
export function formatRiskLevel(level: RiskLevel | null | undefined): string {
  if (!level) return "—";
  const map: Record<RiskLevel, string> = {
    low: "Low Risk",
    medium: "Medium Risk",
    high: "High Risk",
  };
  return map[level] ?? level;
}

/**
 * Get the semantic colour class for a risk level.
 * Returns a Tailwind CSS class string.
 * The actual risk classification always comes from the backend.
 */
export function getRiskLevelColor(
  level: RiskLevel | null | undefined
): string {
  if (!level) return "text-muted-foreground";
  const map: Record<RiskLevel, string> = {
    low: "text-emerald-600",
    medium: "text-amber-600",
    high: "text-red-600",
  };
  return map[level] ?? "text-muted-foreground";
}

/**
 * Get the badge variant for a risk level.
 */
export function getRiskLevelVariant(
  level: RiskLevel | null | undefined
): "success" | "warning" | "danger" | "default" {
  if (!level) return "default";
  const map: Record<RiskLevel, "success" | "warning" | "danger"> = {
    low: "success",
    medium: "warning",
    high: "danger",
  };
  return map[level] ?? "default";
}

// ---------------------------------------------------------------------------
// Score formatting
// ---------------------------------------------------------------------------

/**
 * Format a numeric score for display.
 * Example: 42.5 -> "42.5"
 */
export function formatScore(score: number | null | undefined): string {
  if (score === null || score === undefined) return "—";
  return score.toFixed(1);
}

/**
 * Format a percentage for display.
 * Example: 0.754 -> "75.4%"
 */
export function formatPercent(value: number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  return `${(value * 100).toFixed(1)}%`;
}

/**
 * Format AI confidence score (0-1) for display.
 * Example: 0.87 -> "87%"
 */
export function formatConfidence(value: number | null | undefined): string {
  return formatPercent(value);
}

// ---------------------------------------------------------------------------
// Enum display labels
// ---------------------------------------------------------------------------

export function formatGender(gender: Gender | null | undefined): string {
  if (!gender) return "—";
  const map: Record<Gender, string> = {
    male: "Male",
    female: "Female",
    other: "Other",
    prefer_not_to_say: "Prefer not to say",
  };
  return map[gender] ?? gender;
}

export function formatSessionStatus(
  status: SessionStatus | null | undefined
): string {
  if (!status) return "—";
  const map: Record<SessionStatus, string> = {
    in_progress: "In Progress",
    completed: "Completed",
    abandoned: "Abandoned",
  };
  return map[status] ?? status;
}

export function formatPriority(
  priority: RecommendationPriority | null | undefined
): string {
  if (!priority) return "—";
  const map: Record<RecommendationPriority, string> = {
    high: "High Priority",
    medium: "Medium Priority",
    low: "Low Priority",
  };
  return map[priority] ?? priority;
}
