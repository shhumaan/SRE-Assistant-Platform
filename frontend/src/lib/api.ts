/**
 * Typed functions for each backend call the UI makes.
 * Paths are relative to the Next.js proxy (see api-client.ts).
 */
import axios from "axios";
import { apiClient, extractErrorMessage } from "@/lib/api-client";
import type {
  Action,
  ApprovalRequest,
  CreateIncidentRequest,
  IncidentListResponse,
  IncidentWithRelations,
  Insights,
  PatternsResponse,
  QuickIncidentRequest,
  RejectionRequest,
} from "@/types";

export type ActionItem = {
  description: string;
  owner: string;
  due_date?: string; // the API sends null when unset; the review form treats that as absent
  priority: "low" | "medium" | "high" | "critical";
  status: "open" | "in_progress" | "completed" | "cancelled";
};

/** Matches backend PostmortemResponse (backend/app/schemas/postmortem.py). */
export interface PostmortemResponse {
  id: string;
  incident_id: string;
  author_id: string | null;
  actual_root_cause: string;
  contributing_factors: string[];
  detection_delay_reason: string | null;
  duration_minutes: number;
  users_affected: number | null;
  revenue_impact_usd: number | null;
  what_went_well: string[];
  what_went_wrong: string[];
  lessons_learned: string[];
  action_items: ActionItem[];
  prevention_measures: string[];
  detection_improvements: string[];
  response_improvements: string[];
  ai_hypothesis_correct: boolean | null;
  ai_evaluation_notes: string | null;
  additional_notes: string | null;
  published: boolean;
  published_at: string | null;
  created_at: string;
  updated_at: string;
}

/** Body of POST /postmortems and PATCH /postmortems/{id}. */
export type PostmortemInput = Partial<Omit<PostmortemResponse, "id" | "author_id" | "created_at" | "updated_at" | "published_at">> & {
  incident_id?: string;
};

/** 202 body of POST /incidents/{id}/analyze. */
export interface AnalysisAccepted {
  status: string;
  incident_id: string;
  poll?: string;
}

export interface IncidentListParams {
  page?: number;
  page_size?: number;
  status?: string;
  severity?: string;
  service?: string;
}

export const getErrorMessage = extractErrorMessage;

export const api = {
  // Incidents
  getIncidents: (params: IncidentListParams = {}) =>
    apiClient.get<IncidentListResponse>("/incidents", { params }).then((r) => r.data),

  getIncident: (id: string) =>
    apiClient.get<IncidentWithRelations>(`/incidents/${id}`).then((r) => r.data),

  createIncident: (data: CreateIncidentRequest) =>
    apiClient.post<IncidentWithRelations>("/incidents", data).then((r) => r.data),

  createQuickIncident: (data: QuickIncidentRequest) =>
    apiClient.post<IncidentWithRelations>("/quick-incident", data).then((r) => r.data),

  analyzeIncident: (id: string) =>
    apiClient.post<AnalysisAccepted>(`/incidents/${id}/analyze`).then((r) => r.data),

  // Approvals
  getPendingApprovals: () =>
    apiClient.get<Action[]>("/approvals/pending").then((r) => r.data),

  approveAction: (id: string, body: ApprovalRequest) =>
    apiClient.post<Action>(`/approvals/${id}/approve`, body).then((r) => r.data),

  rejectAction: (id: string, body: RejectionRequest) =>
    apiClient.post<Action>(`/approvals/${id}/reject`, body).then((r) => r.data),

  // Learning
  getInsights: (params: { days?: number } = {}) =>
    apiClient.get<Insights>("/learning/insights", { params }).then((r) => r.data),

  getPatterns: () =>
    apiClient.get<PatternsResponse>("/learning/patterns").then((r) => r.data),

  // Post-incident review. Returns null (not an error) when none exists yet.
  getPostmortem: async (incidentId: string): Promise<PostmortemResponse | null> => {
    try {
      const r = await apiClient.get<PostmortemResponse>(`/incidents/${incidentId}/postmortem`);
      return r.data;
    } catch (error) {
      if (axios.isAxiosError(error) && error.response?.status === 404) return null;
      throw error;
    }
  },

  createPostmortem: (data: PostmortemInput) =>
    apiClient.post<PostmortemResponse>("/postmortems", data).then((r) => r.data),

  updatePostmortem: (id: string, data: PostmortemInput) =>
    apiClient.patch<PostmortemResponse>(`/postmortems/${id}`, data).then((r) => r.data),
};
