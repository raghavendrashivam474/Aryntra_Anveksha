/**
 * audit.ts
 *
 * API functions for the Audit trail (read-only).
 *
 * Endpoints:
 *   GET /audit/events                         -> list events with filters
 *   GET /audit/events/{id}                   -> single event
 *   GET /audit/resources/{type}/{id}         -> resource timeline
 */
import { apiClient } from "./client";
import type {
  AuditEvent,
  AuditEventList,
  AuditAction,
  AuditActorType,
  AuditResourceType,
  AuditOutcome,
} from "@/types";

export interface AuditEventFilters {
  actor_id?: string;
  actor_type?: AuditActorType;
  action?: AuditAction;
  resource_type?: AuditResourceType;
  resource_id?: string;
  outcome?: AuditOutcome;
  correlation_id?: string;
  date_from?: string;  // ISO 8601
  date_to?: string;    // ISO 8601
}

export async function listAuditEvents(
  filters: AuditEventFilters = {}
): Promise<AuditEventList> {
  // Remove undefined values so they are not sent as query params
  const params = Object.fromEntries(
    Object.entries(filters).filter(([, v]) => v !== undefined)
  );
  const { data } = await apiClient.get<AuditEventList>("/audit/events", { params });
  return data;
}

export async function getAuditEvent(eventId: string): Promise<AuditEvent> {
  const { data } = await apiClient.get<AuditEvent>(`/audit/events/${eventId}`);
  return data;
}

export async function getResourceTimeline(
  resourceType: AuditResourceType,
  resourceId: string
): Promise<AuditEventList> {
  const { data } = await apiClient.get<AuditEventList>(
    `/audit/resources/${resourceType}/${resourceId}`
  );
  return data;
}
