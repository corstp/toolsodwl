"""End-to-end API tests for WhatYouCan backend."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_full_backend_workflow():
    with TestClient(app) as client:
        # 1. Health & Dashboard stats
        r = client.get("/api/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

        stats = client.get("/api/dashboard/stats")
        assert stats.status_code == 200
        data = stats.json()
        assert data["total_apps"] >= 10
        assert data["active_policies"] >= 4
        assert data["total_policy_chunks"] >= 10

        # 2. Whitelist Catalog listing & AI Semantic Search (including Computer Vision tools)
        apps_res = client.get("/api/apps")
        assert apps_res.status_code == 200
        apps_list = apps_res.json()
        assert any(a["name"] == "Docker Desktop" for a in apps_list)
        assert any(a["name"] == "NVIDIA CUDA Toolkit" for a in apps_list)
        assert any(a["name"] == "CVAT (Self-Hosted)" for a in apps_list)

        cv_res = client.get("/api/apps", params={"category": "Computer Vision"})
        assert cv_res.status_code == 200
        assert len(cv_res.json()) >= 18

        sem = client.get("/api/apps/ai-search", params={"q": "phần mềm nén file thay thế WinRAR"})
        assert sem.status_code == 200
        sem_data = sem.json()
        matched_names = [item["app"]["name"] for item in sem_data["results"]]
        assert "7-Zip" in matched_names or "WinRAR" in matched_names
        assert len(sem_data["related_policy_snippets"]) > 0

        # 3. AI Policy & Deployment Copilot Q&A
        chat_res = client.post(
            "/api/chat/ask",
            json={
                "question": "Triển khai Docker Desktop trên Windows cho team Dev cần tuân thủ nội quy và cài đặt những bước gì?",
                "user_role": "it_ops",
                "department": "Engineering",
            },
        )
        assert chat_res.status_code == 200
        chat_data = chat_res.json()
        assistant = chat_data["assistant_message"]
        assert "Docker Desktop" in assistant["content"]
        assert len(assistant["citations"]) >= 1
        assert len(assistant["checklist"]) >= 2
        assert any(c["policy_code"] in ("IT-SEC-04", "IT-LIC-03", "IT-OPS-02") for c in assistant["citations"])

        # Feedback on AI answer
        fb = client.post(f"/api/chat/messages/{assistant['id']}/feedback", json={"feedback": "up"})
        assert fb.status_code == 200
        assert fb.json()["feedback"] == "up"

        # 4. Deployment Export (Markdown, AppLocker XML, Intune JSON, PowerShell)
        docker_app = next(a for a in apps_list if a["name"] == "Docker Desktop")
        for fmt in ("markdown", "applocker_xml", "intune_json", "powershell"):
            exp = client.get(f"/api/apps/{docker_app['id']}/export", params={"os_platform": "windows", "format": fmt})
            assert exp.status_code == 200
            assert len(exp.json()["content"]) > 50

        # 5. Policy Upload + Structure-Aware Chunking + Label Info + Impact Scan
        sample_md = b"# Chuong 1: Quy dinh VPN\n\n## Dieu 1.1: Nghiem cam VPN ca nhan\nNghiem cam cai dat AnyDesk va VPN ca nhan ngoai luong.\n\n## Dieu 1.2: Khuyen khich WireGuard\nKhuyen nghi uu tien su dung WireGuard Enterprise da duoc duyet.\n"
        upload = client.post(
            "/api/policies/upload",
            data={
                "code": "IT-NET-99",
                "title": "Quy định VPN & Truy cập từ xa (Test)",
                "category": "network",
                "label_type": "prohibited",
                "version": "1.0",
                "effective_date": "2026-04-01",
                "scope_departments": "All",
            },
            files={"file": ("IT-NET-99.md", sample_md, "text/markdown")},
        )
        assert upload.status_code == 201
        uploaded_pol = upload.json()
        pol_id = uploaded_pol["id"]
        assert uploaded_pol["label_type"] == "prohibited"
        assert uploaded_pol["chunk_count"] >= 2
        chunk_labels = {c["label_type"] for c in uploaded_pol["chunks"]}
        assert "prohibited" in chunk_labels
        assert "recommended" in chunk_labels

        filtered_pol = client.get("/api/policies", params={"label_type": "prohibited"})
        assert filtered_pol.status_code == 200
        assert any(p["code"] == "IT-NET-99" for p in filtered_pol.json())

        impact = client.post(f"/api/policies/{pol_id}/impact")
        assert impact.status_code == 200
        assert impact.json()["policy_code"] == "IT-NET-99"

        # Clean up test policy
        del_pol = client.delete(f"/api/policies/{pol_id}")
        assert del_pol.status_code == 204

        # 6. Whitelist Request Submission + AI Risk Pre-Check + Approval
        req_res = client.post(
            "/api/requests",
            json={
                "requester_name": "Lê Test",
                "requester_email": "test@company.vn",
                "department": "Engineering",
                "requested_app_name": "Insomnia Test Client",
                "requested_vendor": "Kong Inc.",
                "requested_version": ">= 9.0",
                "os_platform": "windows",
                "category": "API Testing & Development",
                "license_type": "Freemium",
                "business_justification": "Kiểm thử REST API nội bộ cho dịch vụ thanh toán.",
                "cloud_sync_or_network": True,
                "requires_admin_rights": False,
            },
        )
        assert req_res.status_code == 201
        req_data = req_res.json()
        assert req_data["ai_risk_analysis"]["risk_score"] >= 40
        assert len(req_data["ai_risk_analysis"]["flags"]) >= 1

        review = client.post(
            f"/api/requests/{req_data['id']}/review",
            json={
                "decision": "conditional_approved",
                "reviewer_name": "SecOps Lead",
                "reviewer_note": "Duyệt có điều kiện: chỉ dùng Scratch Pad offline.",
                "add_to_catalog": True,
            },
        )
        assert review.status_code == 200
        created_app_id = review.json()["created_app_id"]
        assert created_app_id is not None

        # Clean up test app created during test
        client.delete(f"/api/apps/{created_app_id}")
