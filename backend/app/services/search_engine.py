"""Hybrid Search Engine (BM25 + Semantic Synonym Expansion + N-gram Similarity) for Vietnamese & English."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from sqlalchemy.orm import Session, selectinload

from ..models import Application, AppPolicyMapping, Policy, PolicyChunk
from .chunker import normalize_vi


# Domain-specific bilingual synonym & concept clusters for enterprise software governance
CONCEPT_SYNONYMS: dict[str, list[str]] = {
    "archive": ["nen", "giai nen", "zip", "rar", "7z", "7-zip", "winrar", "tar", "compress", "archive"],
    "container": ["docker", "container", "podman", "rancher", "kubernetes", "k8s", "wsl", "ảo hoa", "ao hoa"],
    "api_testing": ["postman", "bruno", "insomnia", "api", "rest", "graphql", "http client", "test api"],
    "ide": ["code", "ide", "editor", "vs code", "vscode", "visual studio", "lap trinh", "soan thao code", "intellij"],
    "browser": ["trinh duyet", "browser", "chrome", "edge", "firefox", "web", "extension"],
    "password": ["mat khau", "password", "vault", "bitwarden", "1password", "keepass", "bao mat tai khoan", "mfa", "2fa"],
    "pdf": ["pdf", "doc pdf", "chinh sua pdf", "adobe", "foxit", "sumatra", "tai lieu", "ky so"],
    "note": ["ghi chu", "note", "notes", "obsidian", "notion", "markdown", "knowledge", "wiki"],
    "remote": ["dieu khien tu xa", "remote", "teamviewer", "anydesk", "rdp", "ssh", "vpn", "wireguard", "tailscale"],
    "database": ["database", "csdl", "sql", "dbeaver", "pgadmin", "postgres", "mysql", "datagrip"],
    "communication": ["chat", "hop", "meeting", "slack", "teams", "zoom", "telegram", "zalo", "nhan tin"],
    "cloud_sync": ["cloud", "dong bo", "sync", "drive", "dropbox", "onedrive", "upload", "du lieu ra ngoai"],
    "install": ["cai dat", "trien khai", "deploy", "setup", "cau hinh", "checklist", "intune", "gpo", "applocker", "winget"],
    "license": ["ban quyen", "license", "thuong mai", "mien phi", "free", "open source", "ma nguon mo", "crack"],
    "security": ["bao mat", "an ninh", "noi quy", "chinh sach", "policy", "cam", "han che", "whitelist", "blacklist", "rui ro"],
    "ai_tool": ["ai", "chatgpt", "copilot", "llm", "gemini", "claude", "cursor", "du lieu nhay cam"],
    "cv_general": ["computer vision", "cv", "thi giac may tinh", "xu ly anh", "image", "video", "opencv", "pytorch", "yolo", "deep learning", "vision"],
    "cv_labeling": ["gan nhan", "label", "labeling", "annotation", "annotate", "cvat", "label studio", "anylabeling", "roboflow", "bounding box", "segmentation", "ocr", "dataset", "fiftyone"],
    "cv_gpu": ["gpu", "cuda", "nvidia", "cudnn", "tensorrt", "openvino", "onnx", "inference", "edge", "accelerate", "tang toc"],
    "cv_env": ["conda", "miniforge", "anaconda", "mamba", "python", "pycharm", "cmake", "msvc", "build tools", "moi truong"],
    "cv_3d_media": ["3d", "point cloud", "lidar", "ply", "pcd", "cloudcompare", "meshlab", "ffmpeg", "rtsp", "vlc", "gimp", "netron", "camera", "realsense", "basler", "pylon", "aoi", "mlflow"],
}


def tokenize(text: str) -> list[str]:
    norm = normalize_vi(text)
    return re.findall(r"[a-z0-9][a-z0-9\-\+]*", norm)


def expand_query_concepts(query: str) -> tuple[list[str], set[str]]:
    """Return raw normalized tokens + expanded semantic concept tokens."""
    norm = normalize_vi(query)
    base_tokens = tokenize(query)
    expanded = set(base_tokens)

    for _concept, terms in CONCEPT_SYNONYMS.items():
        if any(term in norm for term in terms):
            for term in terms:
                for tok in tokenize(term):
                    expanded.add(tok)

    return base_tokens, expanded


def _char_trigrams(text: str) -> Counter[str]:
    norm = normalize_vi(text)
    if len(norm) < 3:
        return Counter([norm]) if norm else Counter()
    return Counter(norm[i : i + 3] for i in range(len(norm) - 2))


def _cosine_counter(a: Counter[str], b: Counter[str]) -> float:
    if not a or not b:
        return 0.0
    common = set(a.keys()) & set(b.keys())
    if not common:
        return 0.0
    dot = sum(a[k] * b[k] for k in common)
    mag_a = math.sqrt(sum(v * v for v in a.values()))
    mag_b = math.sqrt(sum(v * v for v in b.values()))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


def _bm25_scores(docs_tokens: list[list[str]], query_tokens: list[str]) -> list[float]:
    n_docs = len(docs_tokens)
    if n_docs == 0 or not query_tokens:
        return [0.0] * n_docs

    avgdl = sum(len(d) for d in docs_tokens) / max(n_docs, 1)
    df: dict[str, int] = {}
    for doc in docs_tokens:
        for tok in set(doc):
            df[tok] = df.get(tok, 0) + 1

    k1 = 1.5
    b = 0.75
    scores = []
    for doc in docs_tokens:
        tf = Counter(doc)
        dl = len(doc)
        score = 0.0
        for q in query_tokens:
            if q not in tf:
                continue
            idf = math.log(1 + (n_docs - df.get(q, 0) + 0.5) / (df.get(q, 0) + 0.5))
            num = tf[q] * (k1 + 1)
            den = tf[q] + k1 * (1 - b + b * dl / max(avgdl, 1.0))
            score += idf * (num / den)
        scores.append(score)
    return scores


@dataclass
class AppSearchHit:
    app: Application
    score: float
    match_reasons: list[str]


@dataclass
class PolicyChunkHit:
    chunk: PolicyChunk
    policy: Policy
    score: float


def search_applications(
    db: Session,
    query: str,
    status_filter: str | None = None,
    os_filter: str | None = None,
    category_filter: str | None = None,
    limit: int = 10,
) -> list[AppSearchHit]:
    """Hybrid search across Applications using exact match, BM25, semantic concept expansion, and trigrams."""
    apps = (
        db.query(Application)
        .options(
            selectinload(Application.versions),
            selectinload(Application.policy_mappings).selectinload(AppPolicyMapping.policy),
        )
        .all()
    )

    filtered: list[Application] = []
    for app in apps:
        if status_filter and app.status != status_filter:
            continue
        if category_filter and category_filter.lower() not in app.category.lower():
            continue
        if os_filter:
            platforms = {v.os_platform.lower() for v in app.versions}
            if os_filter.lower() not in platforms:
                continue
        filtered.append(app)

    if not query.strip():
        return [AppSearchHit(app=a, score=1.0, match_reasons=["Danh mục Whitelist"]) for a in filtered[:limit]]

    norm_q = normalize_vi(query)
    base_tokens, expanded_tokens = expand_query_concepts(query)
    q_trigrams = _char_trigrams(norm_q)

    doc_texts: list[str] = []
    docs_tokens: list[list[str]] = []
    for app in filtered:
        version_text = " ".join(
            f"{v.os_platform} {v.deploy_method} {' '.join(v.security_configs)}" for v in app.versions
        )
        policy_text = " ".join(m.requirement_summary for m in app.policy_mappings)
        combined = " ".join(
            [
                app.name,
                app.slug,
                app.vendor,
                app.category,
                app.description,
                app.usage_notes,
                " ".join(app.tags or []),
                " ".join(app.allowed_departments or []),
                version_text,
                policy_text,
            ]
        )
        doc_texts.append(combined)
        docs_tokens.append(tokenize(combined))

    bm25_base = _bm25_scores(docs_tokens, base_tokens)
    bm25_exp = _bm25_scores(docs_tokens, list(expanded_tokens))
    max_bm25 = max(bm25_base + [1.0])
    max_exp = max(bm25_exp + [1.0])

    hits: list[AppSearchHit] = []
    for idx, app in enumerate(filtered):
        reasons: list[str] = []
        score = 0.0

        norm_name = normalize_vi(app.name)
        norm_slug = normalize_vi(app.slug)
        norm_tags = [normalize_vi(t) for t in (app.tags or [])]

        # Exact or substring name match (strongest signal)
        if norm_name in norm_q or norm_q in norm_name or norm_slug in norm_q:
            score += 3.5
            reasons.append(f"Khớp trực tiếp tên ứng dụng ({app.name})")

        # Tag / category match
        matched_tags = [t for t in norm_tags if t and (t in norm_q or any(tok == t for tok in expanded_tokens))]
        if matched_tags:
            score += min(1.5, 0.5 * len(matched_tags))
            reasons.append(f"Khớp nhóm/thẻ: {', '.join(matched_tags[:3])}")

        # BM25 direct + expanded semantic concepts
        if bm25_base[idx] > 0:
            score += 2.0 * (bm25_base[idx] / max_bm25)
            reasons.append("Khớp từ khóa mô tả & cấu hình")
        if bm25_exp[idx] > 0:
            score += 1.4 * (bm25_exp[idx] / max_exp)
            if not reasons:
                reasons.append("Khớp ngữ nghĩa theo mục đích sử dụng")

        # Character trigram similarity for typo tolerance
        tri_sim = _cosine_counter(q_trigrams, _char_trigrams(f"{app.name} {app.category} {' '.join(app.tags or [])}"))
        score += 1.0 * tri_sim

        if score >= 0.45:
            hits.append(AppSearchHit(app=app, score=round(score, 3), match_reasons=reasons or ["Liên quan ngữ nghĩa"]))

    hits.sort(key=lambda h: (-h.score, h.app.name))
    return hits[:limit]


def search_policy_chunks(
    db: Session,
    query: str,
    department: str | None = None,
    only_active: bool = True,
    limit: int = 6,
) -> list[PolicyChunkHit]:
    """Hybrid search across PolicyChunks with clause-level citation metadata."""
    q = db.query(PolicyChunk).join(Policy).options(selectinload(PolicyChunk.policy))
    if only_active:
        q = q.filter(Policy.status == "active")
    chunks = q.all()

    filtered: list[PolicyChunk] = []
    for ch in chunks:
        if department and department.lower() != "all":
            scopes = [s.lower() for s in (ch.policy.scope_departments or ["all"])]
            if "all" not in scopes and department.lower() not in scopes:
                continue
        filtered.append(ch)

    if not filtered or not query.strip():
        return []

    norm_q = normalize_vi(query)
    base_tokens, expanded_tokens = expand_query_concepts(query)

    docs_tokens = [
        tokenize(f"{ch.policy.code} {ch.policy.title} {ch.section_ref} {ch.heading} {ch.content} {' '.join(ch.keywords or [])}")
        for ch in filtered
    ]

    bm25_base = _bm25_scores(docs_tokens, base_tokens)
    bm25_exp = _bm25_scores(docs_tokens, list(expanded_tokens))
    max_b = max(bm25_base + [1.0])
    max_e = max(bm25_exp + [1.0])

    hits: list[PolicyChunkHit] = []
    for idx, ch in enumerate(filtered):
        score = 0.0
        if normalize_vi(ch.policy.code) in norm_q:
            score += 3.0
        if bm25_base[idx] > 0:
            score += 2.2 * (bm25_base[idx] / max_b)
        if bm25_exp[idx] > 0:
            score += 1.5 * (bm25_exp[idx] / max_e)
        if score >= 0.35:
            hits.append(PolicyChunkHit(chunk=ch, policy=ch.policy, score=round(score, 3)))

    hits.sort(key=lambda h: -h.score)
    return hits[:limit]
