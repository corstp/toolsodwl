"""Pydantic v2 request and response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


# ---------- Application & Version Schemas ----------

class AppVersionBase(BaseModel):
    version_constraint: str = Field(..., min_length=1, max_length=80)
    os_platform: Literal["windows", "macos", "linux", "web"] = "windows"
    sha256_hash: str = ""
    publisher_signature: str = ""
    deploy_method: str = "manual"
    install_command: str = ""
    install_checklist: list[str] = Field(default_factory=list)
    security_configs: list[str] = Field(default_factory=list)


class AppVersionCreate(AppVersionBase):
    pass


class AppVersionOut(AppVersionBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    app_id: str
    created_at: datetime


class AppPolicyMappingCreate(BaseModel):
    policy_id: str
    section_ref: str = ""
    requirement_summary: str
    is_mandatory: bool = True


class AppPolicyMappingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    policy_id: str
    policy_code: str = ""
    policy_title: str = ""
    section_ref: str
    requirement_summary: str
    is_mandatory: bool


class ApplicationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=160)
    slug: str | None = None
    vendor: str = Field(..., min_length=1, max_length=160)
    category: str = Field(..., min_length=1, max_length=100)
    status: Literal["approved", "conditional", "restricted", "blocked"] = "approved"
    risk_level: Literal["low", "medium", "high", "critical"] = "low"
    license_type: str = "Free / Enterprise"
    description: str = ""
    usage_notes: str = ""
    allowed_departments: list[str] = Field(default_factory=lambda: ["All"])
    tags: list[str] = Field(default_factory=list)
    alternative_app_slugs: list[str] = Field(default_factory=list)
    homepage_url: str = ""
    versions: list[AppVersionCreate] = Field(default_factory=list)


class ApplicationUpdate(BaseModel):
    name: str | None = None
    vendor: str | None = None
    category: str | None = None
    status: Literal["approved", "conditional", "restricted", "blocked"] | None = None
    risk_level: Literal["low", "medium", "high", "critical"] | None = None
    license_type: str | None = None
    description: str | None = None
    usage_notes: str | None = None
    allowed_departments: list[str] | None = None
    tags: list[str] | None = None
    alternative_app_slugs: list[str] | None = None
    homepage_url: str | None = None


class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    slug: str
    vendor: str
    category: str
    status: str
    risk_level: str
    license_type: str
    description: str
    usage_notes: str
    allowed_departments: list[str]
    tags: list[str]
    alternative_app_slugs: list[str]
    homepage_url: str
    created_at: datetime
    updated_at: datetime
    versions: list[AppVersionOut] = Field(default_factory=list)
    policy_mappings: list[AppPolicyMappingOut] = Field(default_factory=list)


class SemanticSearchResult(BaseModel):
    app: ApplicationOut
    score: float
    match_reasons: list[str] = Field(default_factory=list)


class SemanticSearchResponse(BaseModel):
    query: str
    ai_summary: str
    results: list[SemanticSearchResult]
    related_policy_snippets: list[dict[str, Any]] = Field(default_factory=list)


# ---------- Policy Schemas ----------

class PolicyChunkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    chunk_index: int
    section_ref: str
    heading: str
    label_type: str = "caution"
    content: str
    keywords: list[str]


class PolicyCreate(BaseModel):
    code: str = Field(..., min_length=2, max_length=40)
    title: str = Field(..., min_length=2, max_length=240)
    category: Literal["security", "installation", "license", "network", "developer"] = "security"
    label_type: Literal["warning", "prohibited", "recommended", "caution"] = "caution"
    version: str = "1.0"
    status: Literal["active", "draft", "archived"] = "active"
    effective_date: str = "2026-01-01"
    summary: str = ""
    content_md: str = Field(..., min_length=10)
    scope_departments: list[str] = Field(default_factory=lambda: ["All"])


class PolicyUpdate(BaseModel):
    title: str | None = None
    category: Literal["security", "installation", "license", "network", "developer"] | None = None
    label_type: Literal["warning", "prohibited", "recommended", "caution"] | None = None
    version: str | None = None
    status: Literal["active", "draft", "archived"] | None = None
    effective_date: str | None = None
    summary: str | None = None
    content_md: str | None = None
    scope_departments: list[str] | None = None


class PolicyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    code: str
    title: str
    category: str
    label_type: str = "caution"
    version: str
    status: str
    effective_date: str
    summary: str
    content_md: str
    source_filename: str
    scope_departments: list[str]
    created_at: datetime
    updated_at: datetime
    chunk_count: int = 0
    chunks: list[PolicyChunkOut] = Field(default_factory=list)


class PolicyImpactWarning(BaseModel):
    app_id: str
    app_name: str
    app_status: str
    severity: Literal["high", "medium", "low"]
    reason: str
    matched_section: str


class PolicyImpactResponse(BaseModel):
    policy_code: str
    policy_title: str
    warnings: list[PolicyImpactWarning]
    summary: str


# ---------- Whitelist Request & AI Risk Schemas ----------

class WhitelistRequestCreate(BaseModel):
    requester_name: str = Field(..., min_length=1, max_length=120)
    requester_email: str = Field(..., min_length=3, max_length=160)
    department: str = "Engineering"
    requested_app_name: str = Field(..., min_length=1, max_length=160)
    requested_vendor: str = ""
    requested_version: str = "latest"
    os_platform: Literal["windows", "macos", "linux", "web"] = "windows"
    category: str = "Productivity"
    license_type: str = "Unknown"
    business_justification: str = Field(..., min_length=5)
    cloud_sync_or_network: bool = False
    requires_admin_rights: bool = False


class WhitelistRequestReview(BaseModel):
    decision: Literal["approved", "conditional_approved", "rejected"]
    reviewer_name: str = "Security Officer"
    reviewer_note: str = ""
    add_to_catalog: bool = True
    usage_notes: str = ""


class WhitelistRequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    requester_name: str
    requester_email: str
    department: str
    requested_app_name: str
    requested_vendor: str
    requested_version: str
    os_platform: str
    category: str
    license_type: str
    business_justification: str
    cloud_sync_or_network: bool
    requires_admin_rights: bool
    status: str
    ai_risk_analysis: dict[str, Any]
    reviewer_note: str
    reviewed_by: str
    created_app_id: str | None
    created_at: datetime
    updated_at: datetime


# ---------- Chat / AI Copilot Schemas ----------

class ChatAskRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)
    session_id: str | None = None
    user_role: Literal["employee", "it_ops", "security"] = "employee"
    department: str = "All"
    os_platform: str | None = None


class ChatMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    session_id: str
    role: str
    content: str
    intent: str
    citations: list[dict[str, Any]]
    matched_apps: list[dict[str, Any]]
    checklist: list[str]
    provider_used: str
    feedback: str | None
    created_at: datetime


class ChatSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    user_role: str
    department: str
    created_at: datetime
    updated_at: datetime
    messages: list[ChatMessageOut] = Field(default_factory=list)


class ChatAskResponse(BaseModel):
    session_id: str
    user_message: ChatMessageOut
    assistant_message: ChatMessageOut


class ChatFeedbackRequest(BaseModel):
    feedback: Literal["up", "down"]


# ---------- Deployment Export & Dashboard Schemas ----------

class DeploymentExportOut(BaseModel):
    app_name: str
    os_platform: str
    format: str
    filename: str
    content: str
    checklist: list[str]
    mandatory_policies: list[dict[str, Any]]


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    actor: str
    action: str
    entity_type: str
    entity_id: str
    summary: str
    details: dict[str, Any]
    created_at: datetime


class AIProviderConfigUpdate(BaseModel):
    ai_provider: Literal["auto", "grounded_local", "gemini", "openai", "ollama"]
    gemini_api_key: str | None = None
    gemini_model: str | None = None
    openai_api_key: str | None = None
    openai_base_url: str | None = None
    openai_model: str | None = None
    ollama_base_url: str | None = None
    ollama_model: str | None = None


class AIProviderStatusOut(BaseModel):
    configured_provider: str
    effective_provider: str
    gemini_configured: bool
    gemini_model: str
    openai_configured: bool
    openai_base_url: str
    openai_model: str
    ollama_base_url: str
    ollama_model: str


class DashboardStatsOut(BaseModel):
    total_apps: int
    approved_apps: int
    conditional_apps: int
    restricted_apps: int
    blocked_apps: int
    active_policies: int
    total_policy_chunks: int
    pending_requests: int
    total_chat_questions: int
    effective_ai_provider: str
    recent_audits: list[AuditLogOut]
