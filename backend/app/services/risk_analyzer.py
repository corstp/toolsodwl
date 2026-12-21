"""AI Risk & Compliance Pre-Screening for Whitelist Requests and Policy Impact Analysis."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session, selectinload

from ..models import Application, Policy
from .chunker import normalize_vi
from .search_engine import search_applications, search_policy_chunks


def analyze_whitelist_request(
    db: Session,
    app_name: str,
    vendor: str,
    category: str,
    license_type: str,
    os_platform: str,
    department: str,
    justification: str,
    cloud_sync_or_network: bool,
    requires_admin_rights: bool,
) -> dict[str, Any]:
    """
    Perform automated compliance & risk pre-screening for a new software request:
    1. Check exact match in existing Whitelist / Blacklist.
    2. Suggest already-approved alternatives in the same functional category.
    3. Cross-check against active internal IT policies.
    4. Compute risk score, recommended decision, and mandatory deployment conditions.
    """
    risk_score = 20
    flags: list[dict[str, str]] = []
    conditions: list[str] = []

    norm_req = normalize_vi(f"{app_name} {vendor} {category} {license_type} {justification}")

    # 1. Check existing catalog
    existing_hits = search_applications(db, f"{app_name} {category} {justification}", limit=5)
    exact_match: Application | None = None
    alternatives: list[dict[str, Any]] = []

    for hit in existing_hits:
        a = hit.app
        if normalize_vi(a.name) == normalize_vi(app_name) or normalize_vi(app_name) in normalize_vi(a.name):
            exact_match = a
        elif a.status in ("approved", "conditional"):
            alternatives.append(
                {
                    "id": a.id,
                    "name": a.name,
                    "status": a.status,
                    "category": a.category,
                    "vendor": a.vendor,
                    "reason": f"Đã có sẵn trong Whitelist ({a.status.upper()}) cho nhóm {a.category}",
                }
            )

    if exact_match:
        if exact_match.status == "blocked":
            risk_score = 95
            flags.append(
                {
                    "severity": "critical",
                    "code": "BLACKLIST_MATCH",
                    "message": f"Ứng dụng '{exact_match.name}' hiện đang nằm trong danh sách BỊ CẤM (Blocked). Lý do: {exact_match.usage_notes}",
                }
            )
        elif exact_match.status in ("approved", "conditional"):
            flags.append(
                {
                    "severity": "low",
                    "code": "ALREADY_WHITELISTED",
                    "message": f"Ứng dụng '{exact_match.name}' đã có trong Whitelist với trạng thái {exact_match.status.upper()}. Không cần phê duyệt mới nếu thuộc phòng ban được phép.",
                }
            )

    # 2. Policy & Security Risk Heuristics
    if cloud_sync_or_network or any(k in norm_req for k in ["cloud", "sync", "ai", "gpt", "claude", "remote", "teamviewer", "anydesk"]):
        risk_score += 25
        flags.append(
            {
                "severity": "high",
                "code": "CLOUD_DATA_EXFIL",
                "message": "Ứng dụng có kết nối Cloud/đồng bộ dữ liệu hoặc gửi dữ liệu ra ngoài — cần kiểm tra tuân thủ [IT-SEC-04] về chống rò rỉ dữ liệu nội bộ.",
            }
        )
        conditions.append("Tắt tính năng Cloud Sync / Telemetry và cấm đồng bộ mã nguồn hoặc dữ liệu khách hàng lên máy chủ bên thứ ba.")

    if requires_admin_rights:
        risk_score += 20
        flags.append(
            {
                "severity": "medium",
                "code": "PRIVILEGE_ESCALATION",
                "message": "Yêu cầu quyền Administrator để cài đặt/vận hành — phải triển khai qua IT Ops (Intune/GPO) theo [IT-OPS-02].",
            }
        )
        conditions.append("Triển khai qua kênh quản trị tập trung (Intune/GPO), không cấp quyền Local Admin lâu dài cho người dùng cuối.")

    if any(k in normalize_vi(license_type) for k in ["unknown", "crack", "trial", "commercial", "paid", "thuong mai"]):
        risk_score += 15
        flags.append(
            {
                "severity": "medium",
                "code": "LICENSE_REVIEW",
                "message": f"Loại bản quyền '{license_type}' cần bộ phận Mua sắm/Pháp chế xác minh tuân thủ [IT-LIC-03].",
            }
        )
        conditions.append("Xác nhận giấy phép doanh nghiệp hợp lệ trước khi triển khai trên quy mô phòng ban.")

    if any(k in norm_req for k in ["remote", "anydesk", "teamviewer", "crack", "torrent", "vpn ca nhan"]):
        risk_score += 35
        flags.append(
            {
                "severity": "critical",
                "code": "HIGH_RISK_CATEGORY",
                "message": "Thuộc nhóm phần mềm rủi ro cao (điều khiển từ xa/VPN ngoài luồng/chia sẻ P2P) vi phạm trực tiếp chính sách an ninh mạng.",
            }
        )

    # 3. Cross-check against active Policy Knowledge Base
    policy_query = f"{app_name} {category} {license_type} {'cloud sync' if cloud_sync_or_network else ''} {'admin cai dat' if requires_admin_rights else ''} {justification}"
    policy_hits = search_policy_chunks(db, policy_query, department=department, only_active=True, limit=4)
    related_policies = [
        {
            "policy_code": ph.policy.code,
            "policy_title": ph.policy.title,
            "section_ref": ph.chunk.section_ref,
            "excerpt": ph.chunk.content[:260] + ("..." if len(ph.chunk.content) > 260 else ""),
        }
        for ph in policy_hits
    ]

    risk_score = min(100, risk_score)
    if risk_score >= 75:
        risk_level = "critical" if risk_score >= 90 else "high"
        recommended_decision = "reject"
    elif risk_score >= 45:
        risk_level = "medium"
        recommended_decision = "conditional_approve"
    else:
        risk_level = "low"
        recommended_decision = "approve"

    if not conditions:
        conditions.append("Kiểm tra mã băm SHA-256 và chữ ký số nhà phát hành trước khi cài đặt theo [IT-OPS-02].")

    summary = (
        f"Điểm rủi ro sơ bộ: {risk_score}/100 ({risk_level.upper()}). "
        f"Phát hiện {len(flags)} lưu ý tuân thủ và {len(alternatives)} phần mềm thay thế sẵn có trong Whitelist."
    )

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "recommended_decision": recommended_decision,
        "summary": summary,
        "exact_catalog_match": (
            {"id": exact_match.id, "name": exact_match.name, "status": exact_match.status}
            if exact_match
            else None
        ),
        "flags": flags,
        "recommended_conditions": conditions,
        "approved_alternatives": alternatives[:3],
        "related_policies": related_policies,
    }


def analyze_policy_impact(db: Session, policy: Policy) -> dict[str, Any]:
    """Scan existing applications in the catalog to flag potential impacts/conflicts from a policy."""
    apps = (
        db.query(Application)
        .options(selectinload(Application.versions), selectinload(Application.policy_mappings))
        .all()
    )

    policy_norm = normalize_vi(f"{policy.title} {policy.content_md}")
    warnings: list[dict[str, Any]] = []

    checks = [
        (
            ["cloud", "dong bo", "sync", "upload", "ai"],
            "high",
            "Ứng dụng có liên quan đến đồng bộ Cloud hoặc công cụ AI — cần rà soát lại cấu hình chặn đồng bộ dữ liệu nhạy cảm.",
        ),
        (
            ["docker", "container", "wsl", "ban quyen", "thuong mai"],
            "medium",
            "Ứng dụng liên quan đến bản quyền thương mại hoặc môi trường container — cần đối chiếu điều kiện cấp phép mới.",
        ),
        (
            ["remote", "anydesk", "teamviewer", "nen", "winrar"],
            "high",
            "Ứng dụng thuộc nhóm kiểm soát chặt về lỗ hổng bảo mật hoặc truy cập từ xa.",
        ),
        (
            ["sha-256", "chu ky so", "intune", "gpo", "admin"],
            "low",
            "Cần đảm bảo gói cài đặt đã cập nhật SHA-256 checksum và phương thức triển khai tập trung.",
        ),
    ]

    for app in apps:
        app_norm = normalize_vi(f"{app.name} {app.category} {app.description} {app.usage_notes} {' '.join(app.tags or [])}")
        # Check direct mention of app name in policy chunks
        direct_chunk = None
        for ch in policy.chunks:
            if normalize_vi(app.name) in normalize_vi(ch.content):
                direct_chunk = ch
                break

        if direct_chunk:
            warnings.append(
                {
                    "app_id": app.id,
                    "app_name": app.name,
                    "app_status": app.status,
                    "severity": "high" if app.status != "blocked" else "low",
                    "reason": f"Tên ứng dụng '{app.name}' được nhắc trực tiếp trong nội quy mới tại {direct_chunk.section_ref}.",
                    "matched_section": direct_chunk.section_ref,
                }
            )
            continue

        # Check thematic overlap for non-blocked apps
        if app.status == "blocked":
            continue
        for keywords, sev, msg in checks:
            if any(k in policy_norm for k in keywords) and any(k in app_norm for k in keywords):
                matched_sec = policy.chunks[0].section_ref if policy.chunks else "Quy định chung"
                for ch in policy.chunks:
                    if any(k in normalize_vi(ch.content) for k in keywords):
                        matched_sec = ch.section_ref
                        break
                warnings.append(
                    {
                        "app_id": app.id,
                        "app_name": app.name,
                        "app_status": app.status,
                        "severity": sev,
                        "reason": msg,
                        "matched_section": matched_sec,
                    }
                )
                break

    summary = (
        f"Quét {len(apps)} ứng dụng trong Whitelist đối chiếu với [{policy.code}]: "
        f"phát hiện {len(warnings)} ứng dụng cần rà soát mức độ tuân thủ."
    )
    return {
        "policy_code": policy.code,
        "policy_title": policy.title,
        "warnings": warnings,
        "summary": summary,
    }
