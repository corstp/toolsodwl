"""Whitelist Request & AI-Assisted Risk Pre-Screening Workflow endpoints."""

from __future__ import annotations

import re

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Application, AppVersion, AuditLog, WhitelistRequest
from ..schemas import WhitelistRequestCreate, WhitelistRequestOut, WhitelistRequestReview
from ..services.chunker import normalize_vi
from ..services.risk_analyzer import analyze_whitelist_request

router = APIRouter(prefix="/api/requests", tags=["Approval Workflow"])


@router.get("", response_model=list[WhitelistRequestOut])
def list_requests(
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(WhitelistRequest)
    if status:
        q = q.filter(WhitelistRequest.status == status)
    return q.order_by(WhitelistRequest.created_at.desc()).all()


@router.post("", response_model=WhitelistRequestOut, status_code=201)
def submit_whitelist_request(payload: WhitelistRequestCreate, db: Session = Depends(get_db)):
    ai_analysis = analyze_whitelist_request(
        db=db,
        app_name=payload.requested_app_name,
        vendor=payload.requested_vendor,
        category=payload.category,
        license_type=payload.license_type,
        os_platform=payload.os_platform,
        department=payload.department,
        justification=payload.business_justification,
        cloud_sync_or_network=payload.cloud_sync_or_network,
        requires_admin_rights=payload.requires_admin_rights,
    )

    req = WhitelistRequest(
        **payload.model_dump(),
        status="pending",
        ai_risk_analysis=ai_analysis,
    )
    db.add(req)
    db.flush()

    db.add(
        AuditLog(
            actor=payload.requester_name,
            action="REQUEST_SUBMITTED",
            entity_type="whitelist_request",
            entity_id=req.id,
            summary=(
                f"Gửi yêu cầu Whitelist cho '{req.requested_app_name}' ({req.department}) — "
                f"AI đánh giá rủi ro: {ai_analysis['risk_score']}/100 ({ai_analysis['risk_level'].upper()})."
            ),
            details={"risk_score": ai_analysis["risk_score"], "recommended": ai_analysis["recommended_decision"]},
        )
    )
    db.commit()
    db.refresh(req)
    return req


@router.post("/{request_id}/review", response_model=WhitelistRequestOut)
def review_whitelist_request(
    request_id: str,
    payload: WhitelistRequestReview,
    db: Session = Depends(get_db),
):
    req = db.query(WhitelistRequest).filter(WhitelistRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Không tìm thấy yêu cầu phê duyệt.")

    req.status = payload.decision
    req.reviewed_by = payload.reviewer_name
    req.reviewer_note = payload.reviewer_note

    if payload.decision in ("approved", "conditional_approved") and payload.add_to_catalog:
        app_status = "approved" if payload.decision == "approved" else "conditional"
        slug = re.sub(r"[^a-z0-9]+", "-", normalize_vi(req.requested_app_name)).strip("-") or "app"
        existing = db.query(Application).filter(Application.slug == slug).first()

        ai_conditions = (req.ai_risk_analysis or {}).get("recommended_conditions") or []
        notes = payload.usage_notes or payload.reviewer_note or " ".join(ai_conditions)

        if existing:
            existing.status = app_status
            if notes:
                existing.usage_notes = notes
            req.created_app_id = existing.id
        else:
            new_app = Application(
                name=req.requested_app_name,
                slug=slug,
                vendor=req.requested_vendor or "Unknown Vendor",
                category=req.category,
                status=app_status,
                risk_level=(req.ai_risk_analysis or {}).get("risk_level", "medium"),
                license_type=req.license_type,
                description=req.business_justification,
                usage_notes=notes,
                allowed_departments=[req.department] if app_status == "conditional" else ["All"],
                tags=[req.category.lower(), req.os_platform.lower()],
            )
            db.add(new_app)
            db.flush()

            db.add(
                AppVersion(
                    app_id=new_app.id,
                    version_constraint=req.requested_version or "latest",
                    os_platform=req.os_platform,
                    deploy_method="intune" if req.requires_admin_rights else "self_service",
                    install_checklist=[
                        "Xác minh nguồn tải chính thức và chữ ký số nhà phát hành theo [IT-OPS-02].",
                        "Triển khai theo đúng phạm vi phòng ban đã phê duyệt.",
                    ],
                    security_configs=ai_conditions,
                )
            )
            req.created_app_id = new_app.id

    db.add(
        AuditLog(
            actor=payload.reviewer_name,
            action="REQUEST_REVIEWED",
            entity_type="whitelist_request",
            entity_id=req.id,
            summary=f"Phê duyệt yêu cầu '{req.requested_app_name}' với quyết định: {payload.decision.upper()}.",
            details={"decision": payload.decision, "created_app_id": req.created_app_id},
        )
    )
    db.commit()
    db.refresh(req)
    return req
