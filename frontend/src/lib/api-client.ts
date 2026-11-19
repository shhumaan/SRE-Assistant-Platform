/**
 * Axios instance for the AutoSRE backend.
 *
 * The browser never talks to the backend directly. Every call goes to the
 * Next.js proxy at /api/*, which adds the API key on the server side
 * (see src/app/api/[...path]/route.ts) and forwards to <backend>/api/v1/*.
 * So a path written here as "/incidents" reaches "/api/v1/incidents".
 */
import axios, { AxiosError } from "axios";

export const apiClient = axios.create({
  baseURL: "/api",
  timeout: 30_000,
  headers: { "Content-Type": "application/json" },
});

/** Pull a readable message out of a FastAPI error body (`detail`). */
export function extractErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const data = error.response?.data as
      | { detail?: unknown; message?: unknown; error?: unknown }
      | undefined;
    const detail = data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      // FastAPI validation errors: [{loc: [...], msg: "..."}]
      return detail
        .map((d) => (d && typeof d === "object" && "msg" in d ? String((d as { msg: unknown }).msg) : String(d)))
        .join("; ");
    }
    if (typeof data?.message === "string") return data.message;
    if (typeof data?.error === "string") return data.error;
    if (error.code === "ECONNABORTED") return "The request timed out";
    if (!error.response) return "Cannot reach the server";
    return error.message;
  }
  if (error instanceof Error) return error.message;
  return "Unknown error";
}

// Put the readable message on `error.message`, because the pages show
// `error.message` in toasts.
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    error.message = extractErrorMessage(error);
    return Promise.reject(error);
  }
);

// ─── Calls used by the email-link review page (/admin/[token]) ───────────────

import type {
  Action,
  ApprovalRequest,
  Incident,
  IncidentWithRelations,
  RejectionRequest,
} from "@/types";

export type { Action, Incident };

/** Body returned by POST /notifications/acknowledge. */
export interface AcknowledgeResult {
  status: string;
  acknowledged_at: string;
  response_time_seconds?: number | null;
  sla_met?: boolean | null;
  incident_id?: string | null;
}

/** Exchange the token from the alert email for an acknowledgement. */
export const acknowledgeNotification = (token: string) =>
  apiClient.post<AcknowledgeResult>("/notifications/acknowledge", { token }).then((r) => r.data);

export const getIncident = (id: string) =>
  apiClient.get<IncidentWithRelations>(`/incidents/${id}`).then((r) => r.data);

export const getIncidentActions = (incidentId: string) =>
  apiClient.get<Action[]>(`/actions/incident/${incidentId}`).then((r) => r.data);

export const approveAction = (id: string, body: ApprovalRequest) =>
  apiClient.post<Action>(`/approvals/${id}/approve`, body).then((r) => r.data);

export const rejectAction = (id: string, body: RejectionRequest) =>
  apiClient.post<Action>(`/approvals/${id}/reject`, body).then((r) => r.data);

export const escalateIncident = (
  id: string,
  body: { reason: string; priority?: Incident["severity"] }
) => apiClient.post<Incident>(`/incidents/${id}/escalate`, body).then((r) => r.data);

export const addIncidentFeedback = (
  id: string,
  body: { feedback_text: string; feedback_type?: string }
) => apiClient.post<{ status: string }>(`/incidents/${id}/feedback`, body).then((r) => r.data);
