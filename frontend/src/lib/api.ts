// Typed API client for WhatYouCan Backend (FastAPI) + Standalone Whitelist-Only Mode
import { exportStaticDeployment, queryStaticCatalog } from "./staticCatalog";

export const IS_WHITELIST_ONLY = process.env.NEXT_PUBLIC_WHITELIST_ONLY === "true";

export interface AppVersion {
  id: string;
  app_id: string;
  version_constraint: string;
  os_platform: "windows" | "macos" | "linux" | "web";
  sha256_hash: string;
  publisher_signature: string;
  deploy_method: string;
  install_command: string;
  install_checklist: string[];
  security_configs: string[];
  created_at: string;
}

export interface AppPolicyMapping {
  id: string;
  policy_id: string;
  policy_code: string;
  policy_title: string;
  section_ref: string;
  requirement_summary: string;
  is_mandatory: boolean;
}

export interface Application {
  id: string;
  name: string;
  slug: string;
  vendor: string;
  category: string;
  status: "approved" | "conditional" | "restricted" | "blocked";
  risk_level: "low" | "medium" | "high" | "critical";
  license_type: string;
  description: string;
  usage_notes: string;
  allowed_departments: string[];
  tags: string[];
  alternative_app_slugs: string[];
  homepage_url: string;
  created_at: string;
  updated_at: string;
  versions: AppVersion[];
  policy_mappings: AppPolicyMapping[];
}

export interface SemanticSearchResult {
  app: Application;
  score: number;
  match_reasons: string[];
}

export interface SemanticSearchResponse {
  query: string;
  ai_summary: string;
  results: SemanticSearchResult[];
  related_policy_snippets: {
    policy_id: string;
    policy_code: string;
    policy_title: string;
    section_ref: string;
    excerpt: string;
  }[];
}

export type PolicyLabelType = "prohibited" | "warning" | "caution" | "recommended";

export interface PolicyChunk {
  id: string;
  chunk_index: number;
  section_ref: string;
  heading: string;
  label_type: PolicyLabelType;
  content: string;
  keywords: string[];
}

export interface Policy {
  id: string;
  code: string;
  title: string;
  category: string;
  label_type: PolicyLabelType;
  version: string;
  status: "active" | "draft" | "archived";
  effective_date: string;
  summary: string;
  content_md: string;
  source_filename: string;
  scope_departments: string[];
  created_at: string;
  updated_at: string;
  chunk_count: number;
  chunks: PolicyChunk[];
}

export interface PolicyImpactResponse {
  policy_code: string;
  policy_title: string;
  summary: string;
  warnings: {
    app_id: string;
    app_name: string;
    app_status: string;
    severity: "high" | "medium" | "low";
    reason: string;
    matched_section: string;
  }[];
}

export interface WhitelistRequest {
  id: string;
  requester_name: string;
  requester_email: string;
  department: string;
  requested_app_name: string;
  requested_vendor: string;
  requested_version: string;
  os_platform: string;
  category: string;
  license_type: string;
  business_justification: string;
  cloud_sync_or_network: boolean;
  requires_admin_rights: boolean;
  status: "pending" | "approved" | "conditional_approved" | "rejected";
  ai_risk_analysis: {
    risk_score: number;
    risk_level: string;
    recommended_decision: string;
    summary: string;
    exact_catalog_match?: { id: string; name: string; status: string } | null;
    flags: { severity: string; code: string; message: string }[];
    recommended_conditions: string[];
    approved_alternatives: {
      id: string;
      name: string;
      status: string;
      category: string;
      vendor: string;
      reason: string;
    }[];
    related_policies: {
      policy_code: string;
      policy_title: string;
      section_ref: string;
      excerpt: string;
    }[];
  };
  reviewer_note: string;
  reviewed_by: string;
  created_app_id: string | null;
  created_at: string;
}

export interface Citation {
  policy_id: string;
  policy_code: string;
  policy_title: string;
  policy_version: string;
  section_ref: string;
  label_type?: PolicyLabelType;
  excerpt: string;
  source_type: string;
  mandatory: boolean;
}

export interface MatchedAppSummary {
  id: string;
  name: string;
  slug: string;
  vendor: string;
  category: string;
  status: string;
  risk_level: string;
  allowed_departments: string[];
  usage_notes: string;
  versions: {
    os_platform: string;
    version_constraint: string;
    deploy_method: string;
    install_command: string;
    sha256_hash: string;
  }[];
  alternatives: { id: string; name: string; status: string; category: string }[];
}

export interface ChatMessage {
  id: string;
  session_id: string;
  role: "user" | "assistant";
  content: string;
  intent: string;
  citations: Citation[];
  matched_apps: MatchedAppSummary[];
  checklist: string[];
  provider_used: string;
  feedback: "up" | "down" | null;
  created_at: string;
}

export interface ChatSession {
  id: string;
  title: string;
  user_role: string;
  department: string;
  created_at: string;
  updated_at: string;
  messages: ChatMessage[];
}

export interface DeploymentExport {
  app_name: string;
  os_platform: string;
  format: string;
  filename: string;
  content: string;
  checklist: string[];
  mandatory_policies: {
    policy_code: string;
    policy_title: string;
    section_ref: string;
    requirement_summary: string;
    is_mandatory: boolean;
  }[];
}

export interface AuditLog {
  id: string;
  actor: string;
  action: string;
  entity_type: string;
  entity_id: string;
  summary: string;
  details: Record<string, unknown>;
  created_at: string;
}

export interface DashboardStats {
  total_apps: number;
  approved_apps: number;
  conditional_apps: number;
  restricted_apps: number;
  blocked_apps: number;
  active_policies: number;
  total_policy_chunks: number;
  pending_requests: number;
  total_chat_questions: number;
  effective_ai_provider: string;
  recent_audits: AuditLog[];
}

export interface AIProviderStatus {
  configured_provider: string;
  effective_provider: string;
  gemini_configured: boolean;
  gemini_model: string;
  openai_configured: boolean;
  openai_base_url: string;
  openai_model: string;
  ollama_base_url: string;
  ollama_model: string;
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });
  if (!res.ok) {
    let msg = `HTTP ${res.status}`;
    try {
      const err = await res.json();
      msg = err.detail || msg;
    } catch {
      // ignore
    }
    throw new Error(msg);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const api = {
  // Dashboard & Settings
  getDashboardStats: () => apiFetch<DashboardStats>("/api/dashboard/stats"),
  getAuditLogs: (limit = 50) => apiFetch<AuditLog[]>(`/api/dashboard/audits?limit=${limit}`),
  getAISettings: () => apiFetch<AIProviderStatus>("/api/settings/ai"),
  updateAISettings: (payload: Record<string, unknown>) =>
    apiFetch<AIProviderStatus>("/api/settings/ai", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  // Apps Catalog
  listApps: async (params?: { search?: string; status?: string; os_platform?: string; category?: string }) => {
    if (IS_WHITELIST_ONLY) {
      return queryStaticCatalog(params);
    }
    const qs = new URLSearchParams();
    if (params?.search) qs.set("search", params.search);
    if (params?.status) qs.set("status", params.status);
    if (params?.os_platform) qs.set("os_platform", params.os_platform);
    if (params?.category) qs.set("category", params.category);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return apiFetch<Application[]>(`/api/apps${suffix}`);
  },
  aiSearchApps: (q: string, status?: string, os_platform?: string) => {
    const qs = new URLSearchParams({ q });
    if (status) qs.set("status", status);
    if (os_platform) qs.set("os_platform", os_platform);
    return apiFetch<SemanticSearchResponse>(`/api/apps/ai-search?${qs.toString()}`);
  },
  getApp: (id: string) => apiFetch<Application>(`/api/apps/${id}`),
  createApp: (payload: Record<string, unknown>) =>
    apiFetch<Application>("/api/apps", { method: "POST", body: JSON.stringify(payload) }),
  updateApp: (id: string, payload: Record<string, unknown>) =>
    apiFetch<Application>(`/api/apps/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteApp: (id: string) => apiFetch<void>(`/api/apps/${id}`, { method: "DELETE" }),
  exportAppDeployment: async (id: string, osPlatform: string, format: string) => {
    if (IS_WHITELIST_ONLY) {
      return exportStaticDeployment(id, osPlatform, format);
    }
    return apiFetch<DeploymentExport>(
      `/api/apps/${id}/export?os_platform=${encodeURIComponent(osPlatform)}&format=${encodeURIComponent(format)}`
    );
  },

  // Policies
  listPolicies: (params?: { status?: string; category?: string; label_type?: string; search?: string }) => {
    const qs = new URLSearchParams();
    if (params?.status) qs.set("status", params.status);
    if (params?.category) qs.set("category", params.category);
    if (params?.label_type) qs.set("label_type", params.label_type);
    if (params?.search) qs.set("search", params.search);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return apiFetch<Policy[]>(`/api/policies${suffix}`);
  },
  createPolicy: (payload: Record<string, unknown>) =>
    apiFetch<Policy>("/api/policies", { method: "POST", body: JSON.stringify(payload) }),
  updatePolicy: (id: string, payload: Record<string, unknown>) =>
    apiFetch<Policy>(`/api/policies/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  uploadPolicy: (formData: FormData) =>
    apiFetch<Policy>("/api/policies/upload", { method: "POST", body: formData }),
  deletePolicy: (id: string) => apiFetch<void>(`/api/policies/${id}`, { method: "DELETE" }),
  scanPolicyImpact: (id: string) =>
    apiFetch<PolicyImpactResponse>(`/api/policies/${id}/impact`, { method: "POST" }),

  // Requests
  listRequests: (status?: string) =>
    apiFetch<WhitelistRequest[]>(`/api/requests${status ? `?status=${status}` : ""}`),
  submitRequest: (payload: Record<string, unknown>) =>
    apiFetch<WhitelistRequest>("/api/requests", { method: "POST", body: JSON.stringify(payload) }),
  reviewRequest: (id: string, payload: Record<string, unknown>) =>
    apiFetch<WhitelistRequest>(`/api/requests/${id}/review`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // AI Copilot Chat
  listChatSessions: () => apiFetch<ChatSession[]>("/api/chat/sessions"),
  getChatSession: (id: string) => apiFetch<ChatSession>(`/api/chat/sessions/${id}`),
  deleteChatSession: (id: string) => apiFetch<void>(`/api/chat/sessions/${id}`, { method: "DELETE" }),
  askCopilot: (payload: {
    question: string;
    session_id?: string | null;
    user_role?: "employee" | "it_ops" | "security";
    department?: string;
    os_platform?: string | null;
  }) =>
    apiFetch<{
      session_id: string;
      user_message: ChatMessage;
      assistant_message: ChatMessage;
    }>("/api/chat/ask", { method: "POST", body: JSON.stringify(payload) }),
  sendChatFeedback: (messageId: string, feedback: "up" | "down") =>
    apiFetch<ChatMessage>(`/api/chat/messages/${messageId}/feedback`, {
      method: "POST",
      body: JSON.stringify({ feedback }),
    }),
};
