"""Agentic RAG AI Copilot: combines live Whitelist DB lookup with clause-level Policy Knowledge Base retrieval."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session, selectinload

from ..models import Application, AppPolicyMapping
from .chunker import normalize_vi
from .llm_provider import call_llm
from .search_engine import AppSearchHit, PolicyChunkHit, search_applications, search_policy_chunks


STATUS_VI = {
    "approved": "ĐƯỢC PHÉP CÀI ĐẶT (Approved)",
    "conditional": "ĐƯỢC PHÉP CÓ ĐIỀU KIỆN (Conditional)",
    "restricted": "HẠN CHẾ THEO PHÒNG BAN (Restricted)",
    "blocked": "BỊ CẤM SỬ DỤNG (Blocked)",
}

RISK_VI = {
    "low": "Thấp",
    "medium": "Trung bình",
    "high": "Cao",
    "critical": "Nghiêm trọng",
}


def detect_intent(question: str) -> str:
    norm = normalize_vi(question)
    if any(k in norm for k in ["thay the", "tuong duong", "alternative", "goi y phan mem", "dung gi thay", "phan mem nao"]):
        return "alternative_search"
    if any(k in norm for k in ["trien khai", "cai dat", "deploy", "checklist", "cau hinh", "setup", "intune", "gpo", "applocker", "cach cai"]):
        return "deployment_guide"
    if any(k in norm for k in ["noi quy", "quy dinh", "chinh sach", "policy", "dieu khoan", "tuan thu", "ban quyen", "bao mat", "duoc phep khong", "co duoc"]):
        return "policy_and_status"
    return "general_assistant"


def _detect_os_from_question(question: str, explicit_os: str | None) -> str | None:
    if explicit_os:
        return explicit_os.lower()
    norm = normalize_vi(question)
    if "windows" in norm or "win11" in norm or "win 11" in norm or "win10" in norm:
        return "windows"
    if "macos" in norm or "macbook" in norm or "mac " in norm:
        return "macos"
    if "linux" in norm or "ubuntu" in norm:
        return "linux"
    return None


def _get_alternatives(db: Session, app: Application) -> list[Application]:
    slugs = app.alternative_app_slugs or []
    if not slugs:
        # Fallback: find approved apps in the same category
        return (
            db.query(Application)
            .filter(
                Application.category == app.category,
                Application.status.in_(["approved", "conditional"]),
                Application.id != app.id,
            )
            .limit(3)
            .all()
        )
    return db.query(Application).filter(Application.slug.in_(slugs)).all()


def _serialize_matched_app(app: Application, alternatives: list[Application]) -> dict[str, Any]:
    return {
        "id": app.id,
        "name": app.name,
        "slug": app.slug,
        "vendor": app.vendor,
        "category": app.category,
        "status": app.status,
        "risk_level": app.risk_level,
        "allowed_departments": app.allowed_departments,
        "usage_notes": app.usage_notes,
        "versions": [
            {
                "os_platform": v.os_platform,
                "version_constraint": v.version_constraint,
                "deploy_method": v.deploy_method,
                "install_command": v.install_command,
                "sha256_hash": v.sha256_hash,
            }
            for v in app.versions
        ],
        "alternatives": [
            {"id": alt.id, "name": alt.name, "status": alt.status, "category": alt.category}
            for alt in alternatives
        ],
    }


def _build_citations(
    app_hits: list[AppSearchHit],
    policy_hits: list[PolicyChunkHit],
) -> list[dict[str, Any]]:
    citations: list[dict[str, Any]] = []
    seen: set[str] = set()

    # 1. Direct mandatory policy mappings attached to matched apps
    for hit in app_hits[:2]:
        for mapping in hit.app.policy_mappings:
            if not mapping.policy:
                continue
            key = f"{mapping.policy.code}:{mapping.section_ref}"
            if key in seen:
                continue
            seen.add(key)
            citations.append(
                {
                    "policy_id": mapping.policy.id,
                    "policy_code": mapping.policy.code,
                    "policy_title": mapping.policy.title,
                    "policy_version": mapping.policy.version,
                    "section_ref": mapping.section_ref or "Điều khoản áp dụng",
                    "label_type": mapping.policy.label_type or "caution",
                    "excerpt": mapping.requirement_summary,
                    "source_type": "app_policy_mapping",
                    "mandatory": mapping.is_mandatory,
                }
            )

    # 2. Retrieved policy chunks from hybrid search
    for ph in policy_hits:
        key = f"{ph.policy.code}:{ph.chunk.section_ref}"
        if key in seen:
            continue
        seen.add(key)
        excerpt = ph.chunk.content.strip()
        if len(excerpt) > 420:
            excerpt = excerpt[:417].rstrip() + "..."
        citations.append(
            {
                "policy_id": ph.policy.id,
                "policy_code": ph.policy.code,
                "policy_title": ph.policy.title,
                "policy_version": ph.policy.version,
                "section_ref": ph.chunk.section_ref,
                "label_type": ph.chunk.label_type or ph.policy.label_type or "caution",
                "excerpt": excerpt,
                "source_type": "policy_rag",
                "mandatory": True,
            }
        )
    return citations[:8]


def _extract_deployment_checklist(
    app_hits: list[AppSearchHit],
    os_hint: str | None,
    citations: list[dict[str, Any]],
) -> list[str]:
    checklist: list[str] = []
    seen: set[str] = set()

    def add_item(text: str):
        clean = text.strip()
        if clean and clean not in seen:
            seen.add(clean)
            checklist.append(clean)

    if app_hits:
        primary = app_hits[0].app
        if primary.status == "blocked":
            add_item(f"KHÔNG triển khai hoặc cài đặt {primary.name} (trạng thái BLOCKED).")
            add_item("Gỡ bỏ ngay nếu phát hiện đã tồn tại trên thiết bị đầu cuối.")
            add_item("Chuyển sang sử dụng phần mềm thay thế đã được phê duyệt trong Whitelist.")
            return checklist

        target_versions = [
            v for v in primary.versions if not os_hint or v.os_platform.lower() == os_hint
        ] or list(primary.versions[:1])

        for v in target_versions[:2]:
            for step in (v.install_checklist or []):
                add_item(step)
            for cfg in (v.security_configs or []):
                add_item(f"Cấu hình bảo mật ({v.os_platform}): {cfg}")

        for m in primary.policy_mappings:
            ref = f"[{m.policy.code} | {m.section_ref}] " if m.policy else ""
            add_item(f"{ref}{m.requirement_summary}")

    if not checklist and citations:
        add_item("Kiểm tra ứng dụng mục tiêu trong Danh mục Whitelist trước khi cài đặt.")
        for c in citations[:3]:
            add_item(f"Tuân thủ [{c['policy_code']} | {c['section_ref']}]: {c['excerpt'][:140]}")

    return checklist[:10]


def _build_llm_prompts(
    question: str,
    intent: str,
    user_role: str,
    department: str,
    os_hint: str | None,
    app_hits: list[AppSearchHit],
    alternatives_map: dict[str, list[Application]],
    citations: list[dict[str, Any]],
    checklist: list[str],
) -> tuple[str, str]:
    system_prompt = (
        "Bạn là WhatYouCan AI Copilot — trợ lý chuyên gia về Quản lý Phần mềm Whitelist, "
        "An ninh Thông tin và Triển khai/Cài đặt (IT Ops) trong doanh nghiệp.\n"
        "QUY TẮC BẮT BUỘC:\n"
        "1. Chỉ trả lời dựa trên DỮ LIỆU WHITELIST và NỘI QUY NỘI BỘ được cung cấp dưới đây. Tuyệt đối không bịa đặt trạng thái duyệt hay điều khoản nội quy.\n"
        "2. Mọi yêu cầu tuân thủ phải trích dẫn rõ mã nội quy và điều khoản theo dạng `[MÃ-NỘI-QUY | Điều X.Y]`.\n"
        "3. Nếu ứng dụng không tồn tại trong danh sách Whitelist, hãy nêu rõ 'Chưa có trong danh mục Whitelist' và hướng dẫn tạo Yêu cầu phê duyệt (Whitelist Request).\n"
        "4. Nếu ứng dụng bị CẤM (blocked), cảnh báo rõ và đề xuất phần mềm thay thế đã được duyệt.\n"
        "5. Trả lời bằng tiếng Việt rõ ràng, súc tích, có cấu trúc Markdown (tiêu đề, gạch đầu dòng, checklist)."
    )

    app_context_lines = []
    for hit in app_hits[:4]:
        a = hit.app
        alts = [alt.name for alt in alternatives_map.get(a.id, [])]
        ver_str = "; ".join(
            f"{v.os_platform}: {v.version_constraint} (deploy={v.deploy_method}, cmd={v.install_command or 'N/A'})"
            for v in a.versions
        )
        app_context_lines.append(
            f"- App: {a.name} ({a.vendor}) | Status: {a.status.upper()} | Risk: {a.risk_level} | "
            f"Category: {a.category} | Depts: {', '.join(a.allowed_departments or ['All'])} | "
            f"Notes: {a.usage_notes} | Versions: {ver_str or 'N/A'} | Alternatives: {', '.join(alts) or 'None'}"
        )

    policy_context_lines = [
        f"- [{c['policy_code']} v{c['policy_version']} | {c['section_ref']}] ({c['policy_title']}): {c['excerpt']}"
        for c in citations
    ]

    user_prompt = (
        f"Ngữ cảnh người hỏi: Vai trò={user_role}, Phòng ban={department}, Hệ điều hành quan tâm={os_hint or 'Chưa chỉ định'}, Ý định={intent}\n"
        f"Câu hỏi: {question}\n\n"
        f"=== DỮ LIỆU WHITELIST DB ===\n"
        f"{chr(10).join(app_context_lines) if app_context_lines else '(Không khớp ứng dụng nào trong Whitelist DB)'}\n\n"
        f"=== ĐIỀU KHOẢN NỘI QUY LIÊN QUAN ===\n"
        f"{chr(10).join(policy_context_lines) if policy_context_lines else '(Không tìm thấy điều khoản nội quy liên quan trực tiếp)'}\n\n"
        f"=== CHECKLIST TRIỂN KHAI GỢI Ý TỪ HỆ THỐNG ===\n"
        f"{chr(10).join(f'- {item}' for item in checklist) if checklist else '(Không có)'}\n\n"
        "Hãy tổng hợp câu trả lời rõ ràng, chính xác cho người dùng."
    )
    return system_prompt, user_prompt


def _synthesize_grounded_response(
    question: str,
    intent: str,
    os_hint: str | None,
    app_hits: list[AppSearchHit],
    alternatives_map: dict[str, list[Application]],
    citations: list[dict[str, Any]],
    checklist: list[str],
) -> str:
    """Deterministic zero-hallucination Vietnamese response builder grounded strictly in DB & Policy Chunks."""
    parts: list[str] = []

    if app_hits:
        primary = app_hits[0].app
        status_label = STATUS_VI.get(primary.status, primary.status.upper())
        risk_label = RISK_VI.get(primary.risk_level, primary.risk_level)

        if intent == "alternative_search":
            parts.append(f"### Kết quả phân tích & gợi ý phần mềm trong Whitelist")
            for hit in app_hits[:4]:
                a = hit.app
                badge = STATUS_VI.get(a.status, a.status)
                parts.append(
                    f"- **{a.name}** ({a.vendor}) — **{badge}** | Nhóm: `{a.category}`\n"
                    f"  - {a.description}\n"
                    f"  - *Lưu ý*: {a.usage_notes or 'Áp dụng nội quy phần mềm chung.'}"
                )
            alts = alternatives_map.get(primary.id, [])
            if primary.status in ("blocked", "conditional") and alts:
                alt_list = ", ".join(f"**{x.name}** (`{x.status.upper()}`)" for x in alts)
                parts.append(f"\n> **Đề xuất thay thế ưu tiên**: {alt_list}")
        else:
            parts.append(f"### 1. Trạng thái Whitelist: {primary.name}")
            parts.append(
                f"- **Trạng thái hiện tại**: **{status_label}**\n"
                f"- **Nhà phát hành**: {primary.vendor} | **Mức rủi ro**: {risk_label} | **Bản quyền**: {primary.license_type}\n"
                f"- **Phạm vi phòng ban**: {', '.join(primary.allowed_departments or ['All'])}\n"
                f"- **Ghi chú quản trị**: {primary.usage_notes or primary.description}"
            )

            if primary.status == "blocked":
                alts = alternatives_map.get(primary.id, [])
                if alts:
                    alt_text = ", ".join(f"**{a.name}** ({STATUS_VI.get(a.status, a.status)})" for a in alts)
                    parts.append(
                        f"\n> **Cảnh báo tuân thủ**: `{primary.name}` nằm trong danh sách **BỊ CẤM**. "
                        f"Vui lòng sử dụng phần mềm thay thế đã được phê duyệt: {alt_text}."
                    )
            else:
                # Version & deployment details
                matching_versions = [
                    v for v in primary.versions if not os_hint or v.os_platform.lower() == os_hint
                ] or list(primary.versions)
                if matching_versions:
                    parts.append("\n### 2. Thông số phiên bản & phương thức triển khai")
                    for v in matching_versions[:3]:
                        line = (
                            f"- **{v.os_platform.upper()}**: Phiên bản `{v.version_constraint}` | "
                            f"Triển khai qua `{v.deploy_method}`"
                        )
                        if v.install_command:
                            line += f"\n  - Lệnh cài chuẩn: `{v.install_command}`"
                        if v.sha256_hash:
                            line += f"\n  - Checksum SHA-256: `{v.sha256_hash[:24]}...`"
                        parts.append(line)

            if len(app_hits) > 1:
                others = ", ".join(f"**{h.app.name}** (`{h.app.status}`)" for h in app_hits[1:4])
                parts.append(f"\n*Ứng dụng liên quan khác trong danh mục*: {others}.")
    else:
        if intent in ("deployment_guide", "general_assistant"):
            parts.append(
                "### Lưu ý tra cứu Whitelist\n"
                "Hệ thống **chưa tìm thấy ứng dụng khớp chính xác** trong danh mục Whitelist hiện tại cho câu hỏi này. "
                "Theo nội quy **[IT-SEC-01 | Điều 2.1]**, nhân viên không được tự ý cài đặt phần mềm chưa qua kiểm duyệt — "
                "bạn có thể tạo **Yêu cầu phê duyệt mới** tại mục *Yêu cầu cấp phép* để AI phân tích rủi ro và gửi đội An ninh thông tin duyệt."
            )

    if citations:
        section_num = "3" if app_hits and intent != "alternative_search" else "2"
        parts.append(f"\n### {section_num}. Nội quy & điều khoản cần tuân thủ")
        for c in citations[:5]:
            parts.append(
                f"- **[{c['policy_code']} | {c['section_ref']}]** *(v{c['policy_version']} — {c['policy_title']})*:\n"
                f"  {c['excerpt']}"
            )
    elif not app_hits:
        parts.append(
            "Không tìm thấy điều khoản nội quy trực tiếp nào cho câu hỏi của bạn. "
            "Hãy thử nêu rõ tên ứng dụng, hệ điều hành hoặc chủ đề (ví dụ: *Docker, Postman, WinRAR, mật khẩu, bản quyền, cài đặt Windows*)."
        )

    if checklist and (intent in ("deployment_guide", "policy_and_status", "general_assistant") or app_hits):
        parts.append("\n### Checklist triển khai & cài đặt đề xuất")
        for step in checklist[:8]:
            parts.append(f"- [ ] {step}")

    return "\n".join(parts)


async def answer_copilot_question(
    db: Session,
    question: str,
    user_role: str = "employee",
    department: str = "All",
    explicit_os: str | None = None,
) -> dict[str, Any]:
    """Run hybrid retrieval (Whitelist DB + Policy RAG) and synthesize a strictly cited response."""
    intent = detect_intent(question)
    os_hint = _detect_os_from_question(question, explicit_os)

    app_hits = search_applications(db, question, limit=5)
    # Build enriched query for policy retrieval including matched app names & categories
    policy_query = question
    if app_hits:
        extra_terms = " ".join(
            f"{h.app.name} {h.app.category} {' '.join(h.app.tags or [])}" for h in app_hits[:2]
        )
        policy_query = f"{question} {extra_terms}"

    policy_hits = search_policy_chunks(db, policy_query, department=department, only_active=True, limit=6)

    alternatives_map: dict[str, list[Application]] = {}
    for hit in app_hits[:4]:
        alternatives_map[hit.app.id] = _get_alternatives(db, hit.app)

    citations = _build_citations(app_hits, policy_hits)
    checklist = _extract_deployment_checklist(app_hits, os_hint, citations)

    system_prompt, user_prompt = _build_llm_prompts(
        question=question,
        intent=intent,
        user_role=user_role,
        department=department,
        os_hint=os_hint,
        app_hits=app_hits,
        alternatives_map=alternatives_map,
        citations=citations,
        checklist=checklist,
    )

    llm_answer, provider_used = await call_llm(system_prompt, user_prompt)
    if llm_answer:
        answer_text = llm_answer
    else:
        answer_text = _synthesize_grounded_response(
            question=question,
            intent=intent,
            os_hint=os_hint,
            app_hits=app_hits,
            alternatives_map=alternatives_map,
            citations=citations,
            checklist=checklist,
        )

    matched_apps = [
        _serialize_matched_app(hit.app, alternatives_map.get(hit.app.id, []))
        for hit in app_hits[:4]
    ]

    return {
        "content": answer_text,
        "intent": intent,
        "citations": citations,
        "matched_apps": matched_apps,
        "checklist": checklist,
        "provider_used": provider_used,
    }
