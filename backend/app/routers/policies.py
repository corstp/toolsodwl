"""Policy Knowledge Base management: CRUD, file upload (PDF/DOCX/MD/TXT), auto clause chunking, and AI Impact Scan."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..models import AuditLog, Policy, PolicyChunk
from ..schemas import PolicyChunkOut, PolicyCreate, PolicyImpactResponse, PolicyOut, PolicyUpdate
from ..services.chunker import chunk_policy_document, extract_text_from_upload
from ..services.risk_analyzer import analyze_policy_impact
from ..services.search_engine import search_policy_chunks

router = APIRouter(prefix="/api/policies", tags=["Policy Knowledge Base"])


def _to_policy_out(policy: Policy, include_chunks: bool = True) -> PolicyOut:
    chunks = [PolicyChunkOut.model_validate(c) for c in policy.chunks] if include_chunks else []
    return PolicyOut(
        id=policy.id,
        code=policy.code,
        title=policy.title,
        category=policy.category,
        label_type=policy.label_type or "caution",
        version=policy.version,
        status=policy.status,
        effective_date=policy.effective_date,
        summary=policy.summary,
        content_md=policy.content_md,
        source_filename=policy.source_filename,
        scope_departments=policy.scope_departments or ["All"],
        created_at=policy.created_at,
        updated_at=policy.updated_at,
        chunk_count=len(policy.chunks),
        chunks=chunks,
    )


def _reindex_policy_chunks(db: Session, policy: Policy) -> int:
    db.query(PolicyChunk).filter(PolicyChunk.policy_id == policy.id).delete()
    parsed = chunk_policy_document(policy.content_md, default_label=policy.label_type or "caution")
    for ch in parsed:
        db.add(
            PolicyChunk(
                policy_id=policy.id,
                chunk_index=ch.chunk_index,
                section_ref=ch.section_ref,
                heading=ch.heading,
                label_type=ch.label_type,
                content=ch.content,
                keywords=ch.keywords,
            )
        )
    db.flush()
    return len(parsed)


@router.get("", response_model=list[PolicyOut])
def list_policies(
    status: str | None = Query(default=None),
    category: str | None = Query(default=None),
    label_type: str | None = Query(default=None),
    search: str = Query(default=""),
    db: Session = Depends(get_db),
):
    if search.strip():
        chunk_hits = search_policy_chunks(db, query=search, only_active=(status == "active"), limit=20)
        seen_ids: list[str] = []
        for ch in chunk_hits:
            if label_type and ch.policy.label_type != label_type and ch.chunk.label_type != label_type:
                continue
            if ch.policy.id not in seen_ids:
                seen_ids.append(ch.policy.id)
        policies = (
            db.query(Policy)
            .options(selectinload(Policy.chunks))
            .filter(Policy.id.in_(seen_ids))
            .all()
        )
        by_id = {p.id: p for p in policies}
        ordered = [by_id[pid] for pid in seen_ids if pid in by_id]
        return [_to_policy_out(p, include_chunks=True) for p in ordered]

    q = db.query(Policy).options(selectinload(Policy.chunks))
    if status:
        q = q.filter(Policy.status == status)
    if category:
        q = q.filter(Policy.category == category)
    if label_type:
        q = q.filter(Policy.label_type == label_type)
    policies = q.order_by(Policy.code.asc()).all()
    return [_to_policy_out(p, include_chunks=True) for p in policies]


@router.get("/{policy_id}", response_model=PolicyOut)
def get_policy(policy_id: str, db: Session = Depends(get_db)):
    policy = db.query(Policy).options(selectinload(Policy.chunks)).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Không tìm thấy văn bản nội quy.")
    return _to_policy_out(policy, include_chunks=True)


@router.post("", response_model=PolicyOut, status_code=201)
def create_policy(payload: PolicyCreate, db: Session = Depends(get_db)):
    if db.query(Policy).filter(Policy.code == payload.code).first():
        raise HTTPException(status_code=409, detail=f"Mã nội quy '{payload.code}' đã tồn tại.")

    policy = Policy(
        code=payload.code.strip().upper(),
        title=payload.title.strip(),
        category=payload.category,
        label_type=payload.label_type,
        version=payload.version,
        status=payload.status,
        effective_date=payload.effective_date,
        summary=payload.summary,
        content_md=payload.content_md,
        source_filename=f"{payload.code.strip().upper()}-v{payload.version}.md",
        scope_departments=payload.scope_departments,
    )
    db.add(policy)
    db.flush()
    chunk_cnt = _reindex_policy_chunks(db, policy)

    db.add(
        AuditLog(
            actor="Security Officer",
            action="POLICY_CREATED",
            entity_type="policy",
            entity_id=policy.id,
            summary=f"Ban hành nội quy [{policy.code}] '{policy.title}' ({chunk_cnt} điều khoản đã lập chỉ mục AI).",
            details={"code": policy.code, "version": policy.version, "chunks": chunk_cnt},
        )
    )
    db.commit()
    policy = db.query(Policy).options(selectinload(Policy.chunks)).filter(Policy.id == policy.id).first()
    return _to_policy_out(policy, include_chunks=True)


@router.post("/upload", response_model=PolicyOut, status_code=201)
async def upload_policy_document(
    code: str = Form(...),
    title: str = Form(...),
    category: str = Form("security"),
    label_type: str = Form("caution"),
    version: str = Form("1.0"),
    effective_date: str = Form("2026-01-01"),
    summary: str = Form(""),
    scope_departments: str = Form("All"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    clean_code = code.strip().upper()
    if db.query(Policy).filter(Policy.code == clean_code).first():
        raise HTTPException(status_code=409, detail=f"Mã nội quy '{clean_code}' đã tồn tại.")

    raw_bytes = await file.read()
    extracted = extract_text_from_upload(file.filename or "policy.txt", raw_bytes)
    if len(extracted.strip()) < 10:
        raise HTTPException(status_code=400, detail="Không thể trích xuất nội dung văn bản từ tệp đã tải lên.")

    depts = [d.strip() for d in scope_departments.split(",") if d.strip()] or ["All"]
    valid_label = label_type if label_type in ("warning", "prohibited", "recommended", "caution") else "caution"
    policy = Policy(
        code=clean_code,
        title=title.strip(),
        category=category,
        label_type=valid_label,
        version=version,
        status="active",
        effective_date=effective_date,
        summary=summary or extracted[:220].replace("\n", " "),
        content_md=extracted,
        source_filename=file.filename or f"{clean_code}.txt",
        scope_departments=depts,
    )
    db.add(policy)
    db.flush()
    chunk_cnt = _reindex_policy_chunks(db, policy)

    db.add(
        AuditLog(
            actor="Security Officer",
            action="POLICY_UPLOADED",
            entity_type="policy",
            entity_id=policy.id,
            summary=f"Tải lên tài liệu '{policy.source_filename}' cho nội quy [{policy.code}] ({chunk_cnt} điều khoản).",
            details={"filename": policy.source_filename, "chunks": chunk_cnt},
        )
    )
    db.commit()
    policy = db.query(Policy).options(selectinload(Policy.chunks)).filter(Policy.id == policy.id).first()
    return _to_policy_out(policy, include_chunks=True)


@router.patch("/{policy_id}", response_model=PolicyOut)
def update_policy(policy_id: str, payload: PolicyUpdate, db: Session = Depends(get_db)):
    policy = db.query(Policy).options(selectinload(Policy.chunks)).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Không tìm thấy văn bản nội quy.")

    changes = payload.model_dump(exclude_unset=True)
    for k, v in changes.items():
        setattr(policy, k, v)

    chunk_cnt = len(policy.chunks)
    if "content_md" in changes or "label_type" in changes:
        chunk_cnt = _reindex_policy_chunks(db, policy)

    db.add(
        AuditLog(
            actor="Security Officer",
            action="POLICY_UPDATED",
            entity_type="policy",
            entity_id=policy.id,
            summary=f"Cập nhật nội quy [{policy.code}] ({', '.join(changes.keys())}) — {chunk_cnt} điều khoản.",
            details={"fields": list(changes.keys()), "chunks": chunk_cnt},
        )
    )
    db.commit()
    policy = db.query(Policy).options(selectinload(Policy.chunks)).filter(Policy.id == policy.id).first()
    return _to_policy_out(policy, include_chunks=True)


@router.delete("/{policy_id}", status_code=204)
def delete_policy(policy_id: str, db: Session = Depends(get_db)):
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Không tìm thấy văn bản nội quy.")
    code = policy.code
    db.delete(policy)
    db.add(
        AuditLog(
            actor="Security Officer",
            action="POLICY_DELETED",
            entity_type="policy",
            entity_id=policy_id,
            summary=f"Xóa nội quy [{code}] khỏi kho tri thức.",
            details={},
        )
    )
    db.commit()


@router.post("/{policy_id}/impact", response_model=PolicyImpactResponse)
def scan_policy_impact(policy_id: str, db: Session = Depends(get_db)):
    policy = db.query(Policy).options(selectinload(Policy.chunks)).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Không tìm thấy văn bản nội quy.")
    result = analyze_policy_impact(db, policy)
    return PolicyImpactResponse(**result)
