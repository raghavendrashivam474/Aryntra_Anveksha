/**
 * cn.ts
 *
 * Tailwind CSS class merging utility.
 *
 * Combines clsx (conditional classes) with tailwind-merge
 * (deduplication of conflicting Tailwind classes).
 *
 * Usage:
 *   cn("px-4 py-2", isActive && "bg-primary", className)
 */
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}
