"""FastAPI entrypoint for WhatYouCan — Application Whitelist & AI Policy Assistant."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text

from .config import settings
from .database import Base, SessionLocal, engine
from .models import Policy, PolicyChunk
from .routers import apps, chat, dashboard, policies, requests
from .seed import SEED_POLICIES, seed_initial_data
from .services.chunker import classify_clause_label


def _ensure_label_type_migration() -> None:
    """Safely add label_type columns to existing SQLite tables and backfill existing policies/chunks."""
    with engine.begin() as conn:
        if str(engine.url).startswith("sqlite"):
            pol_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(policies)")).fetchall()}
            if pol_cols and "label_type" not in pol_cols:
                conn.execute(text("ALTER TABLE policies ADD COLUMN label_type VARCHAR(32) NOT NULL DEFAULT 'caution'"))
            chunk_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(policy_chunks)")).fetchall()}
            if chunk_cols and "label_type" not in chunk_cols:
                conn.execute(text("ALTER TABLE policy_chunks ADD COLUMN label_type VARCHAR(32) NOT NULL DEFAULT 'caution'"))

    seed_label_by_code = {p["code"]: p.get("label_type", "caution") for p in SEED_POLICIES}
    db = SessionLocal()
    try:
        for pol in db.query(Policy).all():
            if pol.code in seed_label_by_code and (not pol.label_type or pol.label_type == "caution"):
                pol.label_type = seed_label_by_code[pol.code]
        db.flush()
        for ch in db.query(PolicyChunk).all():
            default_lbl = ch.policy.label_type if ch.policy else "caution"
            ch.label_type = classify_clause_label(f"{ch.heading} {ch.content}", default_label=default_lbl)
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _ensure_label_type_migration()
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="WhatYouCan API",
    description="Nền tảng Quản lý Ứng dụng Whitelist tích hợp AI Tìm kiếm, Phân tích Rủi ro & Hỏi đáp Nội quy Triển khai.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(apps.router)
app.include_router(policies.router)
app.include_router(requests.router)
app.include_router(chat.router)
app.include_router(dashboard.router)


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": settings.app_name,
        "ai_provider": settings.effective_provider(),
    }
