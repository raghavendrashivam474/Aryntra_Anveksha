/**
 * use-audit.ts
 * React Query hooks for audit trail.
 */
"use client";
import { useQuery } from "@tanstack/react-query";
import { listAuditEvents, getAuditEvent, getResourceTimeline } from "@/lib/api";
import type { AuditEventFilters } from "@/lib/api/audit";
import type { AuditResourceType } from "@/types";

export function useAuditEvents(filters: AuditEventFilters = {}) {
  return useQuery({
    queryKey: ["audit", "events", filters],
    queryFn:  () => listAuditEvents(filters),
    staleTime: 30_000,
  });
}

export function useAuditEvent(eventId: string | null) {
  return useQuery({
    queryKey: ["audit", "event", eventId],
    queryFn:  () => getAuditEvent(eventId!),
    enabled:  !!eventId,
  });
}

export function useResourceTimeline(
  resourceType: AuditResourceType | null,
  resourceId: string | null
) {
  return useQuery({
    queryKey: ["audit", "resource", resourceType, resourceId],
    queryFn:  () => getResourceTimeline(resourceType!, resourceId!),
    enabled:  !!resourceType && !!resourceId,
  });
}
