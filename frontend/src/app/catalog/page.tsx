"use client";

import { useEffect, useState } from "react";
import { Plus, Search, ShieldCheck, Sparkles, X, Lock } from "lucide-react";
import { api, Application, IS_WHITELIST_ONLY } from "@/lib/api";
import { RiskBadge, StatusBadge } from "@/components/StatusBadge";
import { AppDetailModal } from "@/components/AppDetailModal";

export default function CatalogPage() {
  const [apps, setApps] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [osFilter, setOsFilter] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [selectedApp, setSelectedApp] = useState<Application | null>(null);
  const [showCreate, setShowCreate] = useState(false);

  // Create form state
  const [form, setForm] = useState({
    name: "",
    vendor: "",
    category: "Productivity",
    status: "approved",
    risk_level: "low",
    license_type: "Free / Enterprise",
    description: "",
    usage_notes: "",
    allowed_departments: "All",
    tags: "",
    os_platform: "windows",
    version_constraint: ">= 1.0.0",
    deploy_method: "intune",
    install_command: "",
  });

  const fetchApps = async () => {
    setLoading(true);
    try {
      const data = await api.listApps({
        search: search.trim() || undefined,
        status: statusFilter || undefined,
        os_platform: osFilter || undefined,
        category: categoryFilter || undefined,
      });
      setApps(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const timer = setTimeout(fetchApps, 200);
    return () => clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search, statusFilter, osFilter, categoryFilter]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.createApp({
      name: form.name,
      vendor: form.vendor,
      category: form.category,
      status: form.status,
      risk_level: form.risk_level,
      license_type: form.license_type,
      description: form.description,
      usage_notes: form.usage_notes,
      allowed_departments: form.allowed_departments
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
      tags: form.tags
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
      versions: [
        {
          os_platform: form.os_platform,
          version_constraint: form.version_constraint,
          deploy_method: form.deploy_method,
          install_command: form.install_command,
          install_checklist: [
            "Kiểm tra chữ ký số nhà phát hành và nguồn tải hợp lệ theo [IT-OPS-02].",
          ],
          security_configs: ["Tắt telemetry không cần thiết trước khi bàn giao."],
        },
      ],
    });
    setShowCreate(false);
    setForm({
      ...form,
      name: "",
      vendor: "",
      description: "",
      usage_notes: "",
      tags: "",
      install_command: "",
    });
    fetchApps();
  };

  return (
    <div className="p-6 lg:p-8 max-w-7xl mx-auto space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2.5">
            <ShieldCheck className="h-6 w-6 text-emerald-400" />
            Danh mục Ứng dụng Whitelist
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Tra cứu trạng thái phê duyệt, phiên bản hợp lệ, điều khoản bảo mật và xuất cấu hình triển khai IT Ops.
          </p>
        </div>
        {IS_WHITELIST_ONLY ? (
          <div className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-xs font-medium text-emerald-300">
            <Lock className="h-3.5 w-3.5" />
            Chỉ hiển thị Danh mục Whitelist · Giới hạn theo IP nội bộ
          </div>
        ) : (
          <button
            onClick={() => setShowCreate(true)}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-sm font-semibold text-white cursor-pointer"
          >
            <Plus className="h-4 w-4" />
            Thêm ứng dụng
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-3 p-4 rounded-2xl bg-[#111827] border border-slate-800">
        <div className="relative flex-1 min-w-[240px]">
          <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Tìm thông minh theo tên, nhóm hoặc mục đích (VD: nén file, api, container)..."
            className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:border-indigo-400"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-slate-200"
        >
          <option value="">Tất cả trạng thái</option>
          <option value="approved">Approved (Được phép)</option>
          <option value="conditional">Conditional (Có điều kiện)</option>
          <option value="restricted">Restricted (Theo phòng ban)</option>
          <option value="blocked">Blocked (Bị cấm)</option>
        </select>
        <select
          value={osFilter}
          onChange={(e) => setOsFilter(e.target.value)}
          className="px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-slate-200"
        >
          <option value="">Tất cả HĐH</option>
          <option value="windows">Windows</option>
          <option value="macos">macOS</option>
          <option value="linux">Linux</option>
          <option value="web">Web</option>
        </select>
        <div className="text-xs text-indigo-300 flex items-center gap-1 px-2">
          <Sparkles className="h-3.5 w-3.5" />
          {apps.length} kết quả
        </div>
      </div>

      {/* Quick Category / Computer Vision Filter Pills */}
      <div className="flex flex-wrap items-center gap-2">
        {[
          { value: "", label: "Tất cả danh mục" },
          { value: "Computer Vision", label: "Computer Vision (Trọn bộ)", accent: true },
          { value: "GPU & Runtime", label: "GPU / CUDA" },
          { value: "Inference & Edge", label: "Inference (ONNX / TensorRT / OpenVINO)" },
          { value: "Annotation & Labeling", label: "Gán nhãn (CVAT / Label Studio)" },
          { value: "Environment", label: "Môi trường Python (Miniforge)" },
          { value: "Build & C++", label: "Build C++ (CMake / MSVC)" },
          { value: "3D & Point Cloud", label: "3D & Point Cloud" },
          { value: "Camera & Sensor SDK", label: "Camera SDK" },
          { value: "Media & Frame Processing", label: "Video / RTSP (FFmpeg / VLC)" },
          { value: "Model Inspection", label: "Model Viewer (Netron)" },
          { value: "Dataset & Evaluation", label: "Dataset (FiftyOne)" },
          { value: "MLOps & Tracking", label: "MLOps (MLflow)" },
        ].map((pill) => {
          const active = categoryFilter === pill.value;
          return (
            <button
              key={pill.value || "all"}
              onClick={() => setCategoryFilter(pill.value)}
              className={`px-3 py-1.5 rounded-xl text-xs font-medium border transition cursor-pointer ${
                active
                  ? "bg-indigo-600 text-white border-indigo-400 shadow-sm"
                  : pill.accent
                  ? "bg-sky-500/15 text-sky-200 border-sky-500/35 hover:bg-sky-500/25"
                  : "bg-[#111827] text-slate-300 border-slate-800 hover:border-slate-600"
              }`}
            >
              {pill.label}
            </button>
          );
        })}
      </div>

      {/* Grid */}
      {loading ? (
        <div className="p-12 text-center text-sm text-slate-400">Đang tải danh mục Whitelist...</div>
      ) : apps.length === 0 ? (
        <div className="p-12 text-center rounded-2xl bg-[#111827] border border-slate-800 text-sm text-slate-400">
          Không tìm thấy ứng dụng phù hợp với bộ lọc hiện tại.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {apps.map((app) => (
            <div
              key={app.id}
              onClick={() => setSelectedApp(app)}
              className="p-5 rounded-2xl bg-[#111827] border border-slate-800 hover:border-indigo-500/50 cursor-pointer transition flex flex-col justify-between gap-4"
            >
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3 className="font-bold text-white text-base">{app.name}</h3>
                    <p className="text-xs text-slate-400 mt-0.5">
                      {app.vendor} · {app.category}
                    </p>
                  </div>
                  <StatusBadge status={app.status} />
                </div>

                <p className="text-xs text-slate-300 leading-relaxed line-clamp-3">
                  {app.description}
                </p>

                <div className="flex flex-wrap gap-1.5">
                  <RiskBadge level={app.risk_level} />
                  {app.versions.map((v) => (
                    <span
                      key={v.id}
                      className="text-[11px] uppercase px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700"
                    >
                      {v.os_platform}
                    </span>
                  ))}
                </div>
              </div>

              <div className="pt-3 border-t border-slate-800/80 flex items-center justify-between text-xs text-slate-400">
                <span>{app.policy_mappings.length} nội quy gắn kết</span>
                <span className="text-indigo-400 font-medium">Chi tiết & Xuất cấu hình →</span>
              </div>
            </div>
          ))}
        </div>
      )}

      <AppDetailModal app={selectedApp} onClose={() => setSelectedApp(null)} />

      {/* Create App Modal */}
      {showCreate && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <form
            onSubmit={handleCreate}
            className="bg-[#111827] border border-slate-700 rounded-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6 space-y-4"
          >
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h2 className="text-lg font-bold text-white">Thêm ứng dụng vào Danh mục Whitelist</h2>
              <button type="button" onClick={() => setShowCreate(false)} className="text-slate-400 hover:text-white">
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div>
                <label className="text-xs text-slate-400 block mb-1">Tên ứng dụng *</label>
                <input
                  required
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                  placeholder="VD: Git for Windows"
                />
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Nhà phát hành *</label>
                <input
                  required
                  value={form.vendor}
                  onChange={(e) => setForm({ ...form, vendor: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                  placeholder="VD: Git SCM"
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
                <label className="text-xs text-slate-400 block mb-1">Trạng thái duyệt</label>
                <select
                  value={form.status}
                  onChange={(e) => setForm({ ...form, status: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                >
                  <option value="approved">Approved</option>
                  <option value="conditional">Conditional</option>
                  <option value="restricted">Restricted</option>
                  <option value="blocked">Blocked</option>
                </select>
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Mức rủi ro</label>
                <select
                  value={form.risk_level}
                  onChange={(e) => setForm({ ...form, risk_level: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                >
                  <option value="low">Thấp (Low)</option>
                  <option value="medium">Trung bình (Medium)</option>
                  <option value="high">Cao (High)</option>
                  <option value="critical">Nghiêm trọng (Critical)</option>
                </select>
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Phòng ban (phân cách bằng dấu phẩy)</label>
                <input
                  value={form.allowed_departments}
                  onChange={(e) => setForm({ ...form, allowed_departments: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                />
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">HĐH triển khai chính</label>
                <select
                  value={form.os_platform}
                  onChange={(e) => setForm({ ...form, os_platform: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                >
                  <option value="windows">Windows</option>
                  <option value="macos">macOS</option>
                  <option value="linux">Linux</option>
                  <option value="web">Web</option>
                </select>
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Phiên bản duyệt</label>
                <input
                  value={form.version_constraint}
                  onChange={(e) => setForm({ ...form, version_constraint: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                />
              </div>
            </div>

            <div>
              <label className="text-xs text-slate-400 block mb-1">Mô tả chức năng</label>
              <textarea
                rows={2}
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
              />
            </div>

            <div>
              <label className="text-xs text-slate-400 block mb-1">Lưu ý / Điều kiện bảo mật</label>
              <textarea
                rows={2}
                value={form.usage_notes}
                onChange={(e) => setForm({ ...form, usage_notes: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
              />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div>
                <label className="text-xs text-slate-400 block mb-1">Lệnh cài đặt chuẩn (Winget/Brew/MSI)</label>
                <input
                  value={form.install_command}
                  onChange={(e) => setForm({ ...form, install_command: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white font-mono"
                  placeholder="winget install --id ..."
                />
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Thẻ từ khóa AI (phân cách bằng dấu phẩy)</label>
                <input
                  value={form.tags}
                  onChange={(e) => setForm({ ...form, tags: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                  placeholder="git, version control, dev"
                />
              </div>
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
                className="px-5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white cursor-pointer"
              >
                Lưu ứng dụng
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
