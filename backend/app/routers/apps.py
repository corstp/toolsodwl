"""Whitelist Applications Catalog, AI Semantic Search, and Deployment Export endpoints."""

from __future__ import annotations

import re

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..models import Application, AppPolicyMapping, AppVersion, AuditLog, Policy
from ..schemas import (
    ApplicationCreate,
    ApplicationOut,
    ApplicationUpdate,
    AppPolicyMappingCreate,
    AppPolicyMappingOut,
    AppVersionCreate,
    AppVersionOut,
    DeploymentExportOut,
    SemanticSearchResponse,
    SemanticSearchResult,
)
from ..services.chunker import normalize_vi
from ..services.deploy_exporter import build_deployment_export
from ..services.search_engine import search_applications, search_policy_chunks

router = APIRouter(prefix="/api/apps", tags=["Whitelist Catalog"])


def _slugify(name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", normalize_vi(name)).strip("-")
    return base or "app"


def _to_app_out(app: Application) -> ApplicationOut:
    mappings = [
        AppPolicyMappingOut(
            id=m.id,
            policy_id=m.policy_id,
            policy_code=m.policy.code if m.policy else "",
            policy_title=m.policy.title if m.policy else "",
            section_ref=m.section_ref,
            requirement_summary=m.requirement_summary,
            is_mandatory=m.is_mandatory,
        )
        for m in app.policy_mappings
    ]
    return ApplicationOut(
        id=app.id,
        name=app.name,
        slug=app.slug,
        vendor=app.vendor,
        category=app.category,
        status=app.status,
        risk_level=app.risk_level,
        license_type=app.license_type,
        description=app.description,
        usage_notes=app.usage_notes,
        allowed_departments=app.allowed_departments or [],
        tags=app.tags or [],
        alternative_app_slugs=app.alternative_app_slugs or [],
        homepage_url=app.homepage_url,
        created_at=app.created_at,
        updated_at=app.updated_at,
        versions=[AppVersionOut.model_validate(v) for v in app.versions],
        policy_mappings=mappings,
    )


def _load_app_or_404(db: Session, app_id: str) -> Application:
    app = (
        db.query(Application)
        .options(
            selectinload(Application.versions),
            selectinload(Application.policy_mappings).selectinload(AppPolicyMapping.policy),
        )
        .filter(Application.id == app_id)
        .first()
    )
    if not app:
        raise HTTPException(status_code=404, detail="Không tìm thấy ứng dụng trong danh mục.")
    return app


@router.get("", response_model=list[ApplicationOut])
def list_applications(
    search: str = Query(default="", description="Từ khóa tìm kiếm nhanh"),
    status: str | None = Query(default=None),
    os_platform: str | None = Query(default=None),
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    if search.strip():
        hits = search_applications(
            db,
            query=search,
            status_filter=status,
            os_filter=os_platform,
            category_filter=category,
            limit=50,
        )
        return [_to_app_out(h.app) for h in hits]

    apps = (
        db.query(Application)
        .options(
            selectinload(Application.versions),
            selectinload(Application.policy_mappings).selectinload(AppPolicyMapping.policy),
        )
        .order_by(Application.name.asc())
        .all()
    )
    results = []
    for app in apps:
        if status and app.status != status:
            continue
        if category and category.lower() not in app.category.lower():
            continue
        if os_platform and os_platform.lower() not in {v.os_platform.lower() for v in app.versions}:
            continue
        results.append(_to_app_out(app))
    return results


@router.get("/ai-search", response_model=SemanticSearchResponse)
def ai_semantic_search(
    q: str = Query(..., min_length=1, description="Truy vấn ngữ nghĩa hoặc nhu cầu sử dụng"),
    status: str | None = Query(default=None),
    os_platform: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    hits = search_applications(db, query=q, status_filter=status, os_filter=os_platform, limit=8)
    policy_hits = search_policy_chunks(db, query=q, only_active=True, limit=3)

    if hits:
        approved = [h.app.name for h in hits if h.app.status == "approved"]
        conditional = [h.app.name for h in hits if h.app.status == "conditional"]
        blocked = [h.app.name for h in hits if h.app.status == "blocked"]
        summary_parts = [f"Tìm thấy {len(hits)} ứng dụng phù hợp với nhu cầu '{q}'."]
        if approved:
            summary_parts.append(f"Được phép ngay (Approved): {', '.join(approved[:3])}.")
        if conditional:
            summary_parts.append(f"Có điều kiện bảo mật (Conditional): {', '.join(conditional[:3])}.")
        if blocked:
            summary_parts.append(f"Lưu ý BỊ CẤM (Blocked): {', '.join(blocked[:2])} — xem ứng dụng thay thế bên dưới.")
        ai_summary = " ".join(summary_parts)
    else:
        ai_summary = (
            f"Chưa tìm thấy ứng dụng nào khớp trực tiếp với '{q}' trong Whitelist. "
            "Bạn có thể hỏi AI Copilot về nội quy liên quan hoặc tạo Yêu cầu cấp phép phần mềm mới."
        )

    return SemanticSearchResponse(
        query=q,
        ai_summary=ai_summary,
        results=[
            SemanticSearchResult(
                app=_to_app_out(h.app),
                score=h.score,
                match_reasons=h.match_reasons,
            )
            for h in hits
        ],
        related_policy_snippets=[
            {
                "policy_id": ph.policy.id,
                "policy_code": ph.policy.code,
                "policy_title": ph.policy.title,
                "section_ref": ph.chunk.section_ref,
                "excerpt": ph.chunk.content[:260] + ("..." if len(ph.chunk.content) > 260 else ""),
            }
            for ph in policy_hits
        ],
    )


@router.get("/{app_id}", response_model=ApplicationOut)
def get_application(app_id: str, db: Session = Depends(get_db)):
    return _to_app_out(_load_app_or_404(db, app_id))


@router.post("", response_model=ApplicationOut, status_code=201)
def create_application(payload: ApplicationCreate, db: Session = Depends(get_db)):
    slug = payload.slug or _slugify(payload.name)
    if db.query(Application).filter(Application.slug == slug).first():
        slug = f"{slug}-{db.query(Application).count() + 1}"

    app = Application(
        name=payload.name,
        slug=slug,
        vendor=payload.vendor,
        category=payload.category,
        status=payload.status,
        risk_level=payload.risk_level,
        license_type=payload.license_type,
        description=payload.description,
        usage_notes=payload.usage_notes,
        allowed_departments=payload.allowed_departments,
        tags=payload.tags,
        alternative_app_slugs=payload.alternative_app_slugs,
        homepage_url=payload.homepage_url,
    )
    db.add(app)
    db.flush()

    for v in payload.versions:
        db.add(AppVersion(app_id=app.id, **v.model_dump()))

    db.add(
        AuditLog(
            actor="Security Officer",
            action="APP_CREATED",
            entity_type="application",
            entity_id=app.id,
            summary=f"Thêm ứng dụng '{app.name}' vào danh mục với trạng thái {app.status.upper()}.",
            details={"status": app.status, "risk_level": app.risk_level},
        )
    )
    db.commit()
    return _to_app_out(_load_app_or_404(db, app.id))


@router.patch("/{app_id}", response_model=ApplicationOut)
def update_application(app_id: str, payload: ApplicationUpdate, db: Session = Depends(get_db)):
    app = _load_app_or_404(db, app_id)
    changes = payload.model_dump(exclude_unset=True)
    for k, v in changes.items():
        setattr(app, k, v)

    db.add(
        AuditLog(
            actor="Security Officer",
            action="APP_UPDATED",
            entity_type="application",
            entity_id=app.id,
            summary=f"Cập nhật thông tin ứng dụng '{app.name}' ({', '.join(changes.keys())}).",
            details=changes,
        )
    )
    db.commit()
    return _to_app_out(_load_app_or_404(db, app.id))


@router.delete("/{app_id}", status_code=204)
def delete_application(app_id: str, db: Session = Depends(get_db)):
    app = _load_app_or_404(db, app_id)
    name = app.name
    db.delete(app)
    db.add(
        AuditLog(
            actor="Security Officer",
            action="APP_DELETED",
            entity_type="application",
            entity_id=app_id,
            summary=f"Xóa ứng dụng '{name}' khỏi danh mục.",
            details={},
        )
    )
    db.commit()


@router.post("/{app_id}/versions", response_model=AppVersionOut, status_code=201)
def add_app_version(app_id: str, payload: AppVersionCreate, db: Session = Depends(get_db)):
    app = _load_app_or_404(db, app_id)
    version = AppVersion(app_id=app.id, **payload.model_dump())
    db.add(version)
    db.add(
        AuditLog(
            actor="IT Ops",
            action="APP_VERSION_ADDED",
            entity_type="application",
            entity_id=app.id,
            summary=f"Thêm cấu hình phiên bản {version.os_platform} ({version.version_constraint}) cho '{app.name}'.",
            details={"os_platform": version.os_platform, "deploy_method": version.deploy_method},
        )
    )
    db.commit()
    db.refresh(version)
    return AppVersionOut.model_validate(version)


@router.post("/{app_id}/policies", response_model=AppPolicyMappingOut, status_code=201)
def link_app_policy(app_id: str, payload: AppPolicyMappingCreate, db: Session = Depends(get_db)):
    app = _load_app_or_404(db, app_id)
    policy = db.query(Policy).filter(Policy.id == payload.policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Không tìm thấy nội quy cần liên kết.")

    mapping = AppPolicyMapping(
        app_id=app.id,
        policy_id=policy.id,
        section_ref=payload.section_ref,
        requirement_summary=payload.requirement_summary,
        is_mandatory=payload.is_mandatory,
    )
    db.add(mapping)
    db.add(
        AuditLog(
            actor="Security Officer",
            action="APP_POLICY_LINKED",
            entity_type="application",
            entity_id=app.id,
            summary=f"Gắn điều khoản [{policy.code} | {payload.section_ref}] cho '{app.name}'.",
            details={"policy_code": policy.code, "section_ref": payload.section_ref},
        )
    )
    db.commit()
    db.refresh(mapping)
    return AppPolicyMappingOut(
        id=mapping.id,
        policy_id=policy.id,
        policy_code=policy.code,
        policy_title=policy.title,
        section_ref=mapping.section_ref,
        requirement_summary=mapping.requirement_summary,
        is_mandatory=mapping.is_mandatory,
    )


@router.get("/{app_id}/export", response_model=DeploymentExportOut)
def export_deployment_config(
    app_id: str,
    os_platform: str = Query(default="windows"),
    format: str = Query(default="markdown", pattern="^(markdown|applocker_xml|intune_json|powershell)$"),
    db: Session = Depends(get_db),
):
    app = _load_app_or_404(db, app_id)
    result = build_deployment_export(app=app, os_platform=os_platform, export_format=format)
    return DeploymentExportOut(**result)
