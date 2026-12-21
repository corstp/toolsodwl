"use client";

import { useEffect, useState } from "react";
import {
  ClipboardCheck,
  Plus,
  Sparkles,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  ShieldAlert,
  X,
} from "lucide-react";
import { api, WhitelistRequest } from "@/lib/api";
import { RiskBadge, StatusBadge } from "@/components/StatusBadge";

export default function RequestsPage() {
  const [requests, setRequests] = useState<WhitelistRequest[]>([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [showCreate, setShowCreate] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [reviewNotes, setReviewNotes] = useState<Record<string, string>>({});

  const [form, setForm] = useState({
    requester_name: "Nguyễn Văn An",
    requester_email: "an.nv@company.vn",
    department: "Engineering",
    requested_app_name: "",
    requested_vendor: "",
    requested_version: "latest",
    os_platform: "windows",
    category: "Productivity",
    license_type: "Freemium",
    business_justification: "",
    cloud_sync_or_network: false,
    requires_admin_rights: false,
  });

  const loadRequests = async () => {
    const data = await api.listRequests(statusFilter || undefined);
    setRequests(data);
  };

  useEffect(() => {
    loadRequests().catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await api.submitRequest(form);
      setShowCreate(false);
      setForm({
        ...form,
        requested_app_name: "",
        requested_vendor: "",
        business_justification: "",
      });
      await loadRequests();
    } finally {
      setSubmitting(false);
    }
  };

  const handleReview = async (
    req: WhitelistRequest,
    decision: "approved" | "conditional_approved" | "rejected"
  ) => {
    await api.reviewRequest(req.id, {
      decision,
      reviewer_name: "Security Officer",
      reviewer_note: reviewNotes[req.id] || "",
      add_to_catalog: decision !== "rejected",
    });
    await loadRequests();
  };

  return (
    <div className="p-6 lg:p-8 max-w-7xl mx-auto space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2.5">
            <ClipboardCheck className="h-6 w-6 text-amber-400" />
            Yêu cầu Cấp phép & AI Phân tích Rủi ro
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Mọi yêu cầu cài đặt phần mềm mới đều được AI tự động chấm điểm rủi ro, đối chiếu nội quy và gợi ý ứng dụng thay thế.
          </p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-sm font-semibold text-white cursor-pointer"
        >
          <Plus className="h-4 w-4" />
          Gửi yêu cầu phần mềm mới
        </button>
      </div>

      {/* Filter Bar */}
      <div className="flex gap-2 flex-wrap">
        {[
          { value: "", label: "Tất cả" },
          { value: "pending", label: "Chờ duyệt" },
          { value: "approved", label: "Đã duyệt (Approved)" },
          { value: "conditional_approved", label: "Duyệt có điều kiện" },
          { value: "rejected", label: "Từ chối" },
        ].map((tab) => (
          <button
            key={tab.value}
            onClick={() => setStatusFilter(tab.value)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-medium border transition cursor-pointer ${
              statusFilter === tab.value
                ? "bg-indigo-600/20 text-indigo-300 border-indigo-500/40"
                : "bg-[#111827] text-slate-400 border-slate-800 hover:text-slate-200"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Request Cards */}
      <div className="space-y-5">
        {requests.length === 0 ? (
          <div className="p-10 text-center rounded-2xl bg-[#111827] border border-slate-800 text-sm text-slate-400">
            Không có yêu cầu nào trong trạng thái này.
          </div>
        ) : (
          requests.map((req) => {
            const ai = req.ai_risk_analysis;
            const score = ai?.risk_score ?? 0;
            const scoreColor =
              score >= 75
                ? "bg-rose-500"
                : score >= 45
                ? "bg-amber-500"
                : "bg-emerald-500";

            return (
              <div
                key={req.id}
                className="rounded-2xl bg-[#111827] border border-slate-800 overflow-hidden"
              >
                {/* Top Header */}
                <div className="p-5 border-b border-slate-800/80 flex flex-wrap items-start justify-between gap-4">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2.5 flex-wrap">
                      <h2 className="text-lg font-bold text-white">{req.requested_app_name}</h2>
                      <StatusBadge status={req.status} />
                      {ai?.risk_level && <RiskBadge level={ai.risk_level} />}
                    </div>
                    <p className="text-xs text-slate-400">
                      Người gửi: <strong className="text-slate-200">{req.requester_name}</strong> ({req.department}) ·
                      HĐH: <span className="uppercase">{req.os_platform}</span> · Phiên bản: {req.requested_version} ·
                      Bản quyền: {req.license_type}
                    </p>
                    <p className="text-sm text-slate-300 pt-1">
                      <span className="text-slate-500">Lý do nghiệp vụ:</span> {req.business_justification}
                    </p>
                  </div>

                  {/* Risk Score Meter */}
                  <div className="min-w-[170px] p-3 rounded-xl bg-slate-950/80 border border-slate-800 space-y-1.5">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-400 flex items-center gap-1">
                        <Sparkles className="h-3.5 w-3.5 text-indigo-400" />
                        AI Risk Score
                      </span>
                      <span className="font-bold text-white">{score}/100</span>
                    </div>
                    <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                      <div className={`h-full ${scoreColor}`} style={{ width: `${score}%` }} />
                    </div>
                    <div className="text-[11px] text-slate-400">
                      AI khuyến nghị:{" "}
                      <strong className="text-indigo-300 uppercase">
                        {ai?.recommended_decision || "review"}
                      </strong>
                    </div>
                  </div>
                </div>

                {/* AI Analysis Breakdown */}
                <div className="p-5 grid grid-cols-1 lg:grid-cols-2 gap-4 bg-slate-950/30">
                  <div className="space-y-3">
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                      <ShieldAlert className="h-4 w-4 text-amber-400" />
                      Cảnh báo tuân thủ & Điều kiện đề xuất
                    </h3>
                    {(ai?.flags || []).length === 0 ? (
                      <p className="text-xs text-emerald-300">Không phát hiện cảnh báo rủi ro nghiêm trọng.</p>
                    ) : (
                      <div className="space-y-2">
                        {ai.flags.map((f, i) => (
                          <div
                            key={i}
                            className="p-2.5 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-200 flex items-start gap-2"
                          >
                            <AlertTriangle className="h-3.5 w-3.5 text-amber-400 shrink-0 mt-0.5" />
                            <span>{f.message}</span>
                          </div>
                        ))}
                      </div>
                    )}

                    {(ai?.recommended_conditions || []).length > 0 && (
                      <div className="p-3 rounded-lg bg-indigo-500/10 border border-indigo-500/20 space-y-1">
                        <p className="text-[11px] font-semibold text-indigo-300">
                          Điều kiện bảo mật AI đề xuất nếu duyệt:
                        </p>
                        <ul className="list-disc pl-4 text-xs text-slate-200 space-y-0.5">
                          {ai.recommended_conditions.map((c, idx) => (
                            <li key={idx}>{c}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>

                  <div className="space-y-3">
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                      Phần mềm thay thế sẵn có & Nội quy liên quan
                    </h3>
                    {(ai?.approved_alternatives || []).length > 0 && (
                      <div className="space-y-1.5">
                        {ai.approved_alternatives.map((alt) => (
                          <div
                            key={alt.id}
                            className="p-2.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-between gap-2 text-xs"
                          >
                            <div>
                              <span className="font-semibold text-emerald-200">{alt.name}</span>
                              <span className="text-slate-400"> — {alt.reason}</span>
                            </div>
                            <StatusBadge status={alt.status} />
                          </div>
                        ))}
                      </div>
                    )}

                    {(ai?.related_policies || []).slice(0, 2).map((p, i) => (
                      <div key={i} className="p-2.5 rounded-lg bg-slate-900 border border-slate-800 text-xs space-y-1">
                        <div className="font-mono text-[11px] text-indigo-300">
                          [{p.policy_code} | {p.section_ref}]
                        </div>
                        <p className="text-slate-400 line-clamp-2">{p.excerpt}</p>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Review Actions */}
                {req.status === "pending" ? (
                  <div className="p-4 border-t border-slate-800 bg-slate-900/50 flex flex-wrap items-center justify-between gap-3">
                    <input
                      value={reviewNotes[req.id] || ""}
                      onChange={(e) => setReviewNotes({ ...reviewNotes, [req.id]: e.target.value })}
                      placeholder="Ghi chú thẩm định của Security Officer (tùy chọn)..."
                      className="flex-1 min-w-[240px] px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-xs text-white"
                    />
                    <div className="flex flex-wrap gap-2">
                      <button
                        onClick={() => handleReview(req, "approved")}
                        className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-xs font-semibold text-white cursor-pointer"
                      >
                        <CheckCircle2 className="h-3.5 w-3.5" />
                        Duyệt & Thêm Whitelist
                      </button>
                      <button
                        onClick={() => handleReview(req, "conditional_approved")}
                        className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-amber-600 hover:bg-amber-500 text-xs font-semibold text-white cursor-pointer"
                      >
                        Duyệt có điều kiện
                      </button>
                      <button
                        onClick={() => handleReview(req, "rejected")}
                        className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-rose-600/20 hover:bg-rose-600/30 text-rose-300 border border-rose-500/30 text-xs font-semibold cursor-pointer"
                      >
                        <XCircle className="h-3.5 w-3.5" />
                        Từ chối
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="px-5 py-3 border-t border-slate-800 bg-slate-900/40 text-xs text-slate-400 flex items-center justify-between">
                    <span>
                      Đã xử lý bởi <strong className="text-slate-200">{req.reviewed_by}</strong>
                      {req.reviewer_note ? ` — "${req.reviewer_note}"` : ""}
                    </span>
                    {req.created_app_id && (
                      <span className="text-emerald-400">✓ Đã tự động đồng bộ vào Danh mục Whitelist</span>
                    )}
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>

      {/* Submit Request Modal */}
      {showCreate && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <form
            onSubmit={handleSubmit}
            className="bg-[#111827] border border-slate-700 rounded-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6 space-y-4"
          >
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h2 className="text-lg font-bold text-white">Gửi Yêu cầu Phê duyệt Phần mềm mới</h2>
              <button type="button" onClick={() => setShowCreate(false)} className="text-slate-400 hover:text-white">
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div>
                <label className="text-xs text-slate-400 block mb-1">Tên phần mềm đề xuất *</label>
                <input
                  required
                  value={form.requested_app_name}
                  onChange={(e) => setForm({ ...form, requested_app_name: e.target.value })}
                  placeholder="VD: Notion Desktop, Figma, Tailscale..."
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                />
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Nhà phát hành</label>
                <input
                  value={form.requested_vendor}
                  onChange={(e) => setForm({ ...form, requested_vendor: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                />
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Người đề xuất *</label>
                <input
                  required
                  value={form.requester_name}
                  onChange={(e) => setForm({ ...form, requester_name: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                />
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Phòng ban</label>
                <input
                  value={form.department}
                  onChange={(e) => setForm({ ...form, department: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                />
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Nhóm công cụ</label>
                <input
                  value={form.category}
                  onChange={(e) => setForm({ ...form, category: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                />
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Loại bản quyền</label>
                <input
                  value={form.license_type}
                  onChange={(e) => setForm({ ...form, license_type: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                />
              </div>
            </div>

            <div>
              <label className="text-xs text-slate-400 block mb-1">Lý do nghiệp vụ cần cài đặt *</label>
              <textarea
                required
                rows={3}
                value={form.business_justification}
                onChange={(e) => setForm({ ...form, business_justification: e.target.value })}
                placeholder="Mô tả rõ mục đích sử dụng và dữ liệu sẽ xử lý trên phần mềm..."
                className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
              />
            </div>

            <div className="flex flex-col sm:flex-row gap-4 p-3.5 rounded-xl bg-slate-900/70 border border-slate-800 text-xs text-slate-200">
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={form.cloud_sync_or_network}
                  onChange={(e) => setForm({ ...form, cloud_sync_or_network: e.target.checked })}
                  className="accent-indigo-500"
                />
                Có đồng bộ Cloud / gửi dữ liệu ra ngoài
              </label>
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={form.requires_admin_rights}
                  onChange={(e) => setForm({ ...form, requires_admin_rights: e.target.checked })}
                  className="accent-indigo-500"
                />
                Yêu cầu quyền Local Admin khi cài đặt
              </label>
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowCreate(false)}
                className="px-4 py-2 rounded-lg bg-slate-800 text-xs text-slate-300"
              >
                Hủy
              </button>
              <button
                type="submit"
                disabled={submitting}
                className="px-5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white cursor-pointer"
              >
                {submitting ? "AI đang phân tích..." : "Gửi & Phân tích rủi ro AI"}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
