"use client";

import { useEffect, useMemo, useState } from "react";
import {
  BookOpenCheck,
  Upload,
  Plus,
  Sparkles,
  AlertTriangle,
  FileText,
  X,
  Search,
  Trash2,
  Tag,
} from "lucide-react";
import { api, Policy, PolicyImpactResponse, PolicyLabelType } from "@/lib/api";
import {
  POLICY_LABEL_META,
  POLICY_LABEL_ORDER,
  PolicyLabelBadge,
  PolicyLabelIcon,
  StatusBadge,
} from "@/components/StatusBadge";

export default function PoliciesPage() {
  const [allPolicies, setAllPolicies] = useState<Policy[]>([]);
  const [selected, setSelected] = useState<Policy | null>(null);
  const [search, setSearch] = useState("");
  const [labelFilter, setLabelFilter] = useState<PolicyLabelType | "">("");
  const [clauseLabelFilter, setClauseLabelFilter] = useState<PolicyLabelType | "">("");
  const [impact, setImpact] = useState<PolicyImpactResponse | null>(null);
  const [scanning, setScanning] = useState(false);

  const [showModal, setShowModal] = useState(false);
  const [mode, setMode] = useState<"markdown" | "upload">("markdown");
  const [file, setFile] = useState<File | null>(null);
  const [form, setForm] = useState<{
    code: string;
    title: string;
    category: string;
    label_type: PolicyLabelType;
    version: string;
    effective_date: string;
    summary: string;
    scope_departments: string;
    content_md: string;
  }>({
    code: "",
    title: "",
    category: "security",
    label_type: "warning",
    version: "1.0",
    effective_date: "2026-04-01",
    summary: "",
    scope_departments: "All",
    content_md: `# Chương 1: Quy định chung\n\n## Điều 1.1: Phạm vi áp dụng\nNhập nội dung điều khoản tại đây...\n`,
  });

  const loadPolicies = async () => {
    const data = await api.listPolicies({
      search: search.trim() || undefined,
    });
    setAllPolicies(data);
    if (!selected && data.length > 0) {
      setSelected(data[0]);
    } else if (selected) {
      const fresh = data.find((p) => p.id === selected.id);
      setSelected(fresh || data[0] || null);
    }
  };

  useEffect(() => {
    const t = setTimeout(loadPolicies, 200);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search]);

  const labelSummaryCounts = useMemo(() => {
    const counts: Record<PolicyLabelType, { policies: number; clauses: number }> = {
      prohibited: { policies: 0, clauses: 0 },
      warning: { policies: 0, clauses: 0 },
      caution: { policies: 0, clauses: 0 },
      recommended: { policies: 0, clauses: 0 },
    };
    for (const p of allPolicies) {
      const pKey = (p.label_type in counts ? p.label_type : "caution") as PolicyLabelType;
      counts[pKey].policies += 1;
      for (const ch of p.chunks) {
        const cKey = (ch.label_type in counts ? ch.label_type : pKey) as PolicyLabelType;
        counts[cKey].clauses += 1;
      }
    }
    return counts;
  }, [allPolicies]);

  const visiblePolicies = useMemo(() => {
    if (!labelFilter) return allPolicies;
    return allPolicies.filter(
      (p) =>
        p.label_type === labelFilter ||
        p.chunks.some((ch) => ch.label_type === labelFilter)
    );
  }, [allPolicies, labelFilter]);

  const visibleChunks = useMemo(() => {
    if (!selected) return [];
    if (!clauseLabelFilter) return selected.chunks;
    return selected.chunks.filter((c) => c.label_type === clauseLabelFilter);
  }, [selected, clauseLabelFilter]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      let created: Policy;
      if (mode === "upload") {
        if (!file) {
          alert("Vui lòng chọn tệp PDF, DOCX, MD hoặc TXT.");
          return;
        }
        const fd = new FormData();
        fd.append("code", form.code);
        fd.append("title", form.title);
        fd.append("category", form.category);
        fd.append("label_type", form.label_type);
        fd.append("version", form.version);
        fd.append("effective_date", form.effective_date);
        fd.append("summary", form.summary);
        fd.append("scope_departments", form.scope_departments);
        fd.append("file", file);
        created = await api.uploadPolicy(fd);
      } else {
        created = await api.createPolicy({
          code: form.code,
          title: form.title,
          category: form.category,
          label_type: form.label_type,
          version: form.version,
          effective_date: form.effective_date,
          summary: form.summary,
          content_md: form.content_md,
          scope_departments: form.scope_departments
            .split(",")
            .map((s) => s.trim())
            .filter(Boolean),
        });
      }
      setShowModal(false);
      setImpact(null);
      setClauseLabelFilter("");
      setSelected(created);
      await loadPolicies();
    } catch (err) {
      alert(err instanceof Error ? err.message : "Lỗi tạo nội quy");
    }
  };

  const handleChangePolicyLabel = async (policy: Policy, newLabel: PolicyLabelType) => {
    const updated = await api.updatePolicy(policy.id, { label_type: newLabel });
    setSelected(updated);
    await loadPolicies();
  };

  const handleScanImpact = async (policy: Policy) => {
    setScanning(true);
    try {
      const res = await api.scanPolicyImpact(policy.id);
      setImpact(res);
    } finally {
      setScanning(false);
    }
  };

  const handleDelete = async (policy: Policy) => {
    if (!confirm(`Xóa văn bản nội quy [${policy.code}]?`)) return;
    await api.deletePolicy(policy.id);
    setSelected(null);
    setImpact(null);
    await loadPolicies();
  };

  const selectedMeta = selected
    ? POLICY_LABEL_META[selected.label_type] || POLICY_LABEL_META.caution
    : POLICY_LABEL_META.caution;

  return (
    <div className="p-6 lg:p-8 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2.5">
            <BookOpenCheck className="h-6 w-6 text-indigo-400" />
            Nội quy & SOP — Phân loại Label Info
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Trực quan hóa văn bản & từng điều khoản theo 4 nhãn hành động:{" "}
            <span className="text-rose-300 font-medium">Prohibited</span>,{" "}
            <span className="text-orange-300 font-medium">Warning</span>,{" "}
            <span className="text-amber-300 font-medium">Caution</span> và{" "}
            <span className="text-emerald-300 font-medium">Recommended</span>.
          </p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-sm font-semibold text-white cursor-pointer"
        >
          <Plus className="h-4 w-4" />
          Thêm / Tải lên nội quy
        </button>
      </div>

      {/* 4 Label Info Interactive Summary Cards */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
        {POLICY_LABEL_ORDER.map((key) => {
          const meta = POLICY_LABEL_META[key];
          const active = labelFilter === key;
          const cnt = labelSummaryCounts[key];
          return (
            <button
              key={key}
              type="button"
              onClick={() => {
                const next = active ? "" : key;
                setLabelFilter(next);
                setClauseLabelFilter(next);
              }}
              className={`text-left p-4 rounded-2xl border transition cursor-pointer space-y-2 ${
                active
                  ? `${meta.cardCls} ring-2 ring-white/25 shadow-lg`
                  : `bg-[#111827] border-slate-800 ${meta.accentBorderCls} hover:bg-slate-900/90`
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <PolicyLabelBadge label={key} size="md" />
                <span className="text-xs font-bold text-white bg-slate-950/70 px-2.5 py-0.5 rounded-full border border-slate-800">
                  {cnt.clauses} điều khoản
                </span>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">{meta.shortDesc}</p>
              <div className="text-[11px] text-slate-400 flex items-center justify-between pt-0.5">
                <span>{cnt.policies} văn bản chính</span>
                <span className={meta.iconColor}>{active ? "Đang lọc ✓" : "Nhấn để lọc →"}</span>
              </div>
            </button>
          );
        })}
      </section>

      {/* Search + Active Filter Indicator */}
      <div className="flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[260px] max-w-xl">
          <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Tìm kiếm điều khoản nội quy (VD: Docker, Postman, WinRAR, SHA-256)..."
            className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-[#111827] border border-slate-700/80 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:border-indigo-400"
          />
        </div>
        {labelFilter && (
          <button
            onClick={() => {
              setLabelFilter("");
              setClauseLabelFilter("");
            }}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 border border-slate-700 cursor-pointer"
          >
            Đang lọc nhãn: <PolicyLabelBadge label={labelFilter} size="xs" />
            <X className="h-3.5 w-3.5 text-slate-400" />
          </button>
        )}
      </div>

      {/* Main Split View */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Policy Cards */}
        <div className="lg:col-span-4 space-y-3">
          {visiblePolicies.length === 0 ? (
            <div className="p-6 rounded-2xl bg-[#111827] border border-slate-800 text-xs text-slate-400 text-center">
              Không có văn bản nội quy nào khớp bộ lọc.
            </div>
          ) : (
            visiblePolicies.map((p) => {
              const active = selected?.id === p.id;
              const meta = POLICY_LABEL_META[p.label_type] || POLICY_LABEL_META.caution;
              const chunkTallies = POLICY_LABEL_ORDER.map((k) => ({
                key: k,
                count: p.chunks.filter((c) => c.label_type === k).length,
              })).filter((x) => x.count > 0);

              return (
                <div
                  key={p.id}
                  onClick={() => {
                    setSelected(p);
                    setImpact(null);
                  }}
                  className={`p-4 rounded-2xl border cursor-pointer transition space-y-2.5 ${
                    meta.accentBorderCls
                  } ${
                    active
                      ? "bg-slate-800/80 border-slate-600 shadow-lg"
                      : "bg-[#111827] border-slate-800 hover:border-slate-700"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 flex-wrap">
                    <div className="flex items-center gap-1.5">
                      <PolicyLabelBadge label={p.label_type} size="sm" />
                      <span className="text-[11px] font-mono text-slate-300 bg-slate-900 px-2 py-0.5 rounded border border-slate-700/80">
                        {p.code}
                      </span>
                    </div>
                    <span className="text-[11px] text-slate-500">v{p.version}</span>
                  </div>

                  <h3 className="font-semibold text-sm text-white leading-snug">{p.title}</h3>

                  {/* Mini breakdown of Label Info across clauses */}
                  <div className="flex flex-wrap gap-1.5 pt-0.5">
                    {chunkTallies.map((t) => (
                      <span
                        key={t.key}
                        className={`text-[10px] font-medium px-2 py-0.5 rounded-md border ${POLICY_LABEL_META[t.key].badgeCls}`}
                      >
                        {t.count} {POLICY_LABEL_META[t.key].label}
                      </span>
                    ))}
                  </div>
                </div>
              );
            })
          )}
        </div>

        {/* Right Policy Detail + Label Info Clauses */}
        <div className="lg:col-span-8">
          {!selected ? (
            <div className="p-10 rounded-2xl bg-[#111827] border border-slate-800 text-center text-sm text-slate-400">
              Chọn một văn bản nội quy ở cột trái để xem chi tiết Label Info từng điều khoản.
            </div>
          ) : (
            <div className="rounded-2xl bg-[#111827] border border-slate-800 p-6 space-y-5">
              {/* Policy Label Info Banner */}
              <div className={`p-4 rounded-xl border ${selectedMeta.bannerCls} space-y-3`}>
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="space-y-1.5">
                    <div className="flex items-center gap-2 flex-wrap">
                      <PolicyLabelBadge label={selected.label_type} size="md" />
                      <span className="text-xs font-mono font-bold px-2.5 py-0.5 rounded bg-slate-950/60 text-white border border-white/15">
                        {selected.code} · v{selected.version}
                      </span>
                      <StatusBadge status={selected.status} />
                    </div>
                    <h2 className="text-xl font-bold text-white">{selected.title}</h2>
                    <p className="text-xs opacity-90">{selected.summary}</p>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => handleScanImpact(selected)}
                      disabled={scanning}
                      className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-950/80 hover:bg-slate-900 text-amber-300 border border-amber-500/35 text-xs font-semibold cursor-pointer"
                    >
                      <Sparkles className="h-3.5 w-3.5" />
                      {scanning ? "Đang quét..." : "AI Quét ảnh hưởng"}
                    </button>
                    <button
                      onClick={() => handleDelete(selected)}
                      className="p-2 rounded-xl bg-slate-950/70 hover:bg-rose-500/25 text-slate-300 hover:text-rose-200 border border-white/10 cursor-pointer"
                      title="Xóa nội quy"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>

                {/* Quick Label Info Switcher for Document */}
                <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-white/10 text-[11px]">
                  <span className="inline-flex items-center gap-1 opacity-80">
                    <Tag className="h-3 w-3" />
                    Nhãn văn bản:
                  </span>
                  {POLICY_LABEL_ORDER.map((k) => {
                    const m = POLICY_LABEL_META[k];
                    const isCurrent = selected.label_type === k;
                    return (
                      <button
                        key={k}
                        type="button"
                        onClick={() => handleChangePolicyLabel(selected, k)}
                        className={`px-2.5 py-1 rounded-lg border text-[11px] font-medium transition cursor-pointer ${
                          isCurrent
                            ? `${m.badgeCls} ring-1 ring-white/40`
                            : "bg-slate-950/50 border-white/10 text-slate-300 hover:bg-slate-900"
                        }`}
                      >
                        {m.label}
                      </button>
                    );
                  })}
                  <span className="ml-auto text-[11px] opacity-75">
                    Hiệu lực: {selected.effective_date}
                  </span>
                </div>
              </div>

              {/* Impact Scan Result */}
              {impact && (
                <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 space-y-3">
                  <div className="flex items-center gap-2 text-xs font-bold text-amber-300 uppercase">
                    <AlertTriangle className="h-4 w-4" />
                    Kết quả AI Quét ảnh hưởng lên Danh mục Whitelist
                  </div>
                  <p className="text-xs text-amber-100">{impact.summary}</p>
                  {impact.warnings.length > 0 && (
                    <div className="space-y-2">
                      {impact.warnings.map((w, idx) => (
                        <div
                          key={idx}
                          className="p-3 rounded-lg bg-slate-950/70 border border-slate-800 flex items-start justify-between gap-3"
                        >
                          <div className="space-y-1">
                            <div className="flex items-center gap-2">
                              <span className="text-xs font-bold text-white">{w.app_name}</span>
                              <StatusBadge status={w.app_status} />
                              <span className="text-[11px] font-mono text-indigo-300">{w.matched_section}</span>
                            </div>
                            <p className="text-xs text-slate-300">{w.reason}</p>
                          </div>
                          <span
                            className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded shrink-0 ${
                              w.severity === "high"
                                ? "bg-rose-500/20 text-rose-300"
                                : "bg-amber-500/20 text-amber-300"
                            }`}
                          >
                            {w.severity}
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {/* Clause Filter Pills */}
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                  Điều khoản theo Label Info ({visibleChunks.length}/{selected.chunks.length})
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  <button
                    onClick={() => setClauseLabelFilter("")}
                    className={`px-2.5 py-1 rounded-lg text-[11px] font-medium border cursor-pointer ${
                      clauseLabelFilter === ""
                        ? "bg-indigo-600/25 text-indigo-200 border-indigo-500/40"
                        : "bg-slate-900 text-slate-400 border-slate-800"
                    }`}
                  >
                    Tất cả
                  </button>
                  {POLICY_LABEL_ORDER.map((k) => {
                    const count = selected.chunks.filter((c) => c.label_type === k).length;
                    return (
                      <button
                        key={k}
                        onClick={() => setClauseLabelFilter(clauseLabelFilter === k ? "" : k)}
                        className={`px-2.5 py-1 rounded-lg text-[11px] font-medium border cursor-pointer transition ${
                          clauseLabelFilter === k
                            ? POLICY_LABEL_META[k].badgeCls
                            : "bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200"
                        }`}
                      >
                        {POLICY_LABEL_META[k].label} ({count})
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Color-coded Label Info Clause Cards */}
              <div className="space-y-3">
                {visibleChunks.length === 0 ? (
                  <div className="p-6 rounded-xl bg-slate-900/60 border border-slate-800 text-xs text-slate-400 text-center">
                    Không có điều khoản nào mang nhãn này trong văn bản hiện tại.
                  </div>
                ) : (
                  visibleChunks.map((ch) => {
                    const cMeta = POLICY_LABEL_META[ch.label_type] || POLICY_LABEL_META.caution;
                    return (
                      <div
                        key={ch.id}
                        className={`p-4 rounded-xl border space-y-2.5 ${cMeta.cardCls}`}
                      >
                        <div className="flex items-center justify-between gap-2 flex-wrap">
                          <div className="flex items-center gap-2 flex-wrap">
                            <PolicyLabelBadge label={ch.label_type} size="sm" />
                            <span className="text-xs font-mono text-slate-200 bg-slate-950/70 border border-white/10 px-2 py-0.5 rounded">
                              {ch.section_ref}
                            </span>
                          </div>
                          <span className="text-[11px] text-slate-400">
                            {cMeta.shortDesc}
                          </span>
                        </div>

                        <div className="text-xs text-slate-100 whitespace-pre-wrap leading-relaxed">
                          {ch.content}
                        </div>

                        {ch.keywords.length > 0 && (
                          <div className="flex flex-wrap gap-1 pt-1">
                            {ch.keywords.slice(0, 8).map((kw) => (
                              <span
                                key={kw}
                                className="text-[10px] px-1.5 py-0.5 rounded bg-slate-950/60 text-slate-300 border border-white/5"
                              >
                                #{kw}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    );
                  })
                )}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Add / Upload Policy Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <form
            onSubmit={handleSubmit}
            className="bg-[#111827] border border-slate-700 rounded-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6 space-y-4"
          >
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h2 className="text-lg font-bold text-white">Ban hành / Tải lên Văn bản Nội quy</h2>
              <button type="button" onClick={() => setShowModal(false)} className="text-slate-400 hover:text-white">
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => setMode("markdown")}
                className={`flex-1 py-2 rounded-lg text-xs font-semibold flex items-center justify-center gap-1.5 border cursor-pointer ${
                  mode === "markdown"
                    ? "bg-indigo-600/20 text-indigo-300 border-indigo-500/50"
                    : "bg-slate-900 text-slate-400 border-slate-800"
                }`}
              >
                <FileText className="h-3.5 w-3.5" />
                Soạn trực tiếp (Markdown)
              </button>
              <button
                type="button"
                onClick={() => setMode("upload")}
                className={`flex-1 py-2 rounded-lg text-xs font-semibold flex items-center justify-center gap-1.5 border cursor-pointer ${
                  mode === "upload"
                    ? "bg-indigo-600/20 text-indigo-300 border-indigo-500/50"
                    : "bg-slate-900 text-slate-400 border-slate-800"
                }`}
              >
                <Upload className="h-3.5 w-3.5" />
                Tải tệp PDF / DOCX / MD
              </button>
            </div>

            {/* 4-option Label Info Selector */}
            <div>
              <label className="text-xs text-slate-400 block mb-2">
                Chọn Label Info chính cho nội quy *
              </label>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                {POLICY_LABEL_ORDER.map((key) => {
                  const m = POLICY_LABEL_META[key];
                  const active = form.label_type === key;
                  return (
                    <button
                      key={key}
                      type="button"
                      onClick={() => setForm({ ...form, label_type: key })}
                      className={`p-2.5 rounded-xl border text-left transition cursor-pointer space-y-1 ${
                        active
                          ? `${m.cardCls} ring-1 ring-white/30`
                          : "bg-slate-950 border-slate-800 hover:border-slate-700"
                      }`}
                    >
                      <div className={`flex items-center gap-1.5 text-xs font-bold ${m.iconColor}`}>
                        <PolicyLabelIcon label={key} className="h-3.5 w-3.5" />
                        {m.label}
                      </div>
                      <p className="text-[10px] text-slate-400 line-clamp-2">{m.shortDesc}</p>
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div>
                <label className="text-xs text-slate-400 block mb-1">Mã nội quy *</label>
                <input
                  required
                  value={form.code}
                  onChange={(e) => setForm({ ...form, code: e.target.value })}
                  placeholder="VD: IT-SEC-05"
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white font-mono"
                />
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Phiên bản & Ngày hiệu lực</label>
                <div className="flex gap-2">
                  <input
                    value={form.version}
                    onChange={(e) => setForm({ ...form, version: e.target.value })}
                    className="w-24 px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                  />
                  <input
                    value={form.effective_date}
                    onChange={(e) => setForm({ ...form, effective_date: e.target.value })}
                    className="flex-1 px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                  />
                </div>
              </div>
              <div className="sm:col-span-2">
                <label className="text-xs text-slate-400 block mb-1">Tiêu đề văn bản nội quy *</label>
                <input
                  required
                  value={form.title}
                  onChange={(e) => setForm({ ...form, title: e.target.value })}
                  placeholder="VD: Nội quy Bảo mật Sử dụng Công cụ AI & Trình duyệt"
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                />
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Nhóm chuyên môn</label>
                <select
                  value={form.category}
                  onChange={(e) => setForm({ ...form, category: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                >
                  <option value="security">An ninh Thông tin (Security)</option>
                  <option value="installation">Triển khai & Cài đặt (Installation)</option>
                  <option value="developer">Công cụ Phát triển (Developer)</option>
                  <option value="license">Bản quyền (License)</option>
                  <option value="network">Mạng & Truy cập (Network)</option>
                </select>
              </div>
              <div>
                <label className="text-xs text-slate-400 block mb-1">Phạm vi phòng ban</label>
                <input
                  value={form.scope_departments}
                  onChange={(e) => setForm({ ...form, scope_departments: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white"
                />
              </div>
            </div>

            {mode === "upload" ? (
              <div className="p-5 rounded-xl border border-dashed border-slate-700 bg-slate-950/60 text-center space-y-2">
                <Upload className="h-6 w-6 text-indigo-400 mx-auto" />
                <input
                  type="file"
                  accept=".pdf,.docx,.md,.txt"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                  className="text-xs text-slate-300"
                />
                <p className="text-[11px] text-slate-500">
                  AI tự động bóc tách theo Chương / Điều và tự gắn nhãn Label Info (Prohibited / Warning / Caution / Recommended) cho từng điều khoản.
                </p>
              </div>
            ) : (
              <div>
                <label className="text-xs text-slate-400 block mb-1">Nội dung nội quy (Markdown / Chương - Điều)</label>
                <textarea
                  rows={8}
                  required
                  value={form.content_md}
                  onChange={(e) => setForm({ ...form, content_md: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-xs font-mono text-white"
                />
              </div>
            )}

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowModal(false)}
                className="px-4 py-2 rounded-lg bg-slate-800 text-xs text-slate-300"
              >
                Hủy
              </button>
              <button
                type="submit"
                className="px-5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white cursor-pointer"
              >
                Lưu & Phân loại AI
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
