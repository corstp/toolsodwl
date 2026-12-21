"""Database ORM models for Whitelist Governance, Policies, AI Copilot, and Audit Logs."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(160), nullable=False, unique=True, index=True)
    vendor: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="approved", index=True
    )  # approved | conditional | restricted | blocked
    risk_level: Mapped[str] = mapped_column(
        String(32), nullable=False, default="low"
    )  # low | medium | high | critical
    license_type: Mapped[str] = mapped_column(String(120), nullable=False, default="Free / Enterprise")
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    usage_notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    allowed_departments: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    tags: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    alternative_app_slugs: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    homepage_url: Mapped[str] = mapped_column(String(300), nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    versions: Mapped[list[AppVersion]] = relationship(
        back_populates="application", cascade="all, delete-orphan", order_by="AppVersion.os_platform"
    )
    policy_mappings: Mapped[list[AppPolicyMapping]] = relationship(
        back_populates="application", cascade="all, delete-orphan"
    )


class AppVersion(Base):
    __tablename__ = "app_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    app_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True
    )
    version_constraint: Mapped[str] = mapped_column(String(80), nullable=False)
    os_platform: Mapped[str] = mapped_column(
        String(40), nullable=False, index=True
    )  # windows | macos | linux | web
    sha256_hash: Mapped[str] = mapped_column(String(128), nullable=False, default="")
    publisher_signature: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    deploy_method: Mapped[str] = mapped_column(
        String(80), nullable=False, default="manual"
    )  # intune | jamf | gpo | winget | manual | self_service
    install_command: Mapped[str] = mapped_column(String(400), nullable=False, default="")
    install_checklist: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    security_configs: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    application: Mapped[Application] = relationship(back_populates="versions")


class Policy(Base):
    __tablename__ = "policies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    code: Mapped[str] = mapped_column(String(40), nullable=False, unique=True, index=True)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    category: Mapped[str] = mapped_column(
        String(80), nullable=False, default="security", index=True
    )  # security | installation | license | network | developer
    label_type: Mapped[str] = mapped_column(
        String(32), nullable=False, default="caution", index=True
    )  # warning | prohibited | recommended | caution
    version: Mapped[str] = mapped_column(String(32), nullable=False, default="1.0")
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="active", index=True
    )  # active | draft | archived
    effective_date: Mapped[str] = mapped_column(String(32), nullable=False, default="2026-01-01")
    summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    content_md: Mapped[str] = mapped_column(Text, nullable=False)
    source_filename: Mapped[str] = mapped_column(String(240), nullable=False, default="")
    scope_departments: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    chunks: Mapped[list[PolicyChunk]] = relationship(
        back_populates="policy", cascade="all, delete-orphan", order_by="PolicyChunk.chunk_index"
    )
    app_mappings: Mapped[list[AppPolicyMapping]] = relationship(
        back_populates="policy", cascade="all, delete-orphan"
    )


class PolicyChunk(Base):
    __tablename__ = "policy_chunks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    policy_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("policies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    section_ref: Mapped[str] = mapped_column(String(160), nullable=False, default="Chung")
    heading: Mapped[str] = mapped_column(String(240), nullable=False, default="")
    label_type: Mapped[str] = mapped_column(
        String(32), nullable=False, default="caution", index=True
    )  # warning | prohibited | recommended | caution
    content: Mapped[str] = mapped_column(Text, nullable=False)
    keywords: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    policy: Mapped[Policy] = relationship(back_populates="chunks")


class AppPolicyMapping(Base):
    __tablename__ = "app_policy_mappings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    app_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True
    )
    policy_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("policies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    section_ref: Mapped[str] = mapped_column(String(120), nullable=False, default="")
    requirement_summary: Mapped[str] = mapped_column(Text, nullable=False)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    application: Mapped[Application] = relationship(back_populates="policy_mappings")
    policy: Mapped[Policy] = relationship(back_populates="app_mappings")


class WhitelistRequest(Base):
    __tablename__ = "whitelist_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    requester_name: Mapped[str] = mapped_column(String(120), nullable=False)
    requester_email: Mapped[str] = mapped_column(String(160), nullable=False)
    department: Mapped[str] = mapped_column(String(100), nullable=False, default="Engineering")
    requested_app_name: Mapped[str] = mapped_column(String(160), nullable=False)
    requested_vendor: Mapped[str] = mapped_column(String(160), nullable=False, default="")
    requested_version: Mapped[str] = mapped_column(String(80), nullable=False, default="latest")
    os_platform: Mapped[str] = mapped_column(String(40), nullable=False, default="windows")
    category: Mapped[str] = mapped_column(String(100), nullable=False, default="Productivity")
    license_type: Mapped[str] = mapped_column(String(120), nullable=False, default="Unknown")
    business_justification: Mapped[str] = mapped_column(Text, nullable=False)
    cloud_sync_or_network: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    requires_admin_rights: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="pending", index=True
    )  # pending | approved | conditional_approved | rejected
    ai_risk_analysis: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    reviewer_note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    reviewed_by: Mapped[str] = mapped_column(String(120), nullable=False, default="")
    created_app_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String(200), nullable=False, default="Hội thoại mới")
    user_role: Mapped[str] = mapped_column(String(60), nullable=False, default="employee")
    department: Mapped[str] = mapped_column(String(100), nullable=False, default="All")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    messages: Mapped[list[ChatMessage]] = relationship(
        back_populates="session", cascade="all, delete-orphan", order_by="ChatMessage.created_at"
    )


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    session_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user | assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)
    intent: Mapped[str] = mapped_column(String(60), nullable=False, default="")
    citations: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)
    matched_apps: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)
    checklist: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    provider_used: Mapped[str] = mapped_column(String(60), nullable=False, default="grounded_local")
    feedback: Mapped[str | None] = mapped_column(String(16), nullable=True)  # up | down
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    session: Mapped[ChatSession] = relationship(back_populates="messages")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    actor: Mapped[str] = mapped_column(String(120), nullable=False, default="system")
    action: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(60), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(60), nullable=False, default="")
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    details: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
