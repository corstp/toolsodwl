"""Dashboard metrics, audit trail, and live AI provider settings endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import Application, AuditLog, ChatMessage, Policy, PolicyChunk, WhitelistRequest
from ..schemas import AIProviderConfigUpdate, AIProviderStatusOut, AuditLogOut, DashboardStatsOut

router = APIRouter(prefix="/api", tags=["Dashboard & Settings"])


@router.get("/dashboard/stats", response_model=DashboardStatsOut)
def get_dashboard_stats(db: Session = Depends(get_db)):
    apps = db.query(Application).all()
    recent_audits = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(10).all()

    return DashboardStatsOut(
        total_apps=len(apps),
        approved_apps=sum(1 for a in apps if a.status == "approved"),
        conditional_apps=sum(1 for a in apps if a.status == "conditional"),
        restricted_apps=sum(1 for a in apps if a.status == "restricted"),
        blocked_apps=sum(1 for a in apps if a.status == "blocked"),
        active_policies=db.query(Policy).filter(Policy.status == "active").count(),
        total_policy_chunks=db.query(PolicyChunk).count(),
        pending_requests=db.query(WhitelistRequest).filter(WhitelistRequest.status == "pending").count(),
        total_chat_questions=db.query(ChatMessage).filter(ChatMessage.role == "user").count(),
        effective_ai_provider=settings.effective_provider(),
        recent_audits=[AuditLogOut.model_validate(a) for a in recent_audits],
    )


@router.get("/dashboard/audits", response_model=list[AuditLogOut])
def list_audit_logs(limit: int = Query(default=50, ge=1, le=200), db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
    return [AuditLogOut.model_validate(l) for l in logs]


@router.get("/settings/ai", response_model=AIProviderStatusOut)
def get_ai_settings():
    return AIProviderStatusOut(
        configured_provider=settings.ai_provider,
        effective_provider=settings.effective_provider(),
        gemini_configured=bool(settings.gemini_api_key),
        gemini_model=settings.gemini_model,
        openai_configured=bool(settings.openai_api_key),
        openai_base_url=settings.openai_base_url,
        openai_model=settings.openai_model,
        ollama_base_url=settings.ollama_base_url,
        ollama_model=settings.ollama_model,
    )


@router.put("/settings/ai", response_model=AIProviderStatusOut)
def update_ai_settings(payload: AIProviderConfigUpdate, db: Session = Depends(get_db)):
    settings.ai_provider = payload.ai_provider
    if payload.gemini_api_key is not None and payload.gemini_api_key != "":
        settings.gemini_api_key = payload.gemini_api_key.strip()
    if payload.gemini_model:
        settings.gemini_model = payload.gemini_model.strip()
    if payload.openai_api_key is not None and payload.openai_api_key != "":
        settings.openai_api_key = payload.openai_api_key.strip()
    if payload.openai_base_url:
        settings.openai_base_url = payload.openai_base_url.strip()
    if payload.openai_model:
        settings.openai_model = payload.openai_model.strip()
    if payload.ollama_base_url:
        settings.ollama_base_url = payload.ollama_base_url.strip()
    if payload.ollama_model:
        settings.ollama_model = payload.ollama_model.strip()

    db.add(
        AuditLog(
            actor="System Admin",
            action="AI_PROVIDER_UPDATED",
            entity_type="settings",
            entity_id="ai_provider",
            summary=f"Cập nhật cấu hình AI Provider sang '{settings.ai_provider}' (đang hoạt động: {settings.effective_provider()}).",
            details={"configured": settings.ai_provider, "effective": settings.effective_provider()},
        )
    )
    db.commit()
    return get_ai_settings()
