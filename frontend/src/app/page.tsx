"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Search,
  Sparkles,
  ShieldCheck,
  AlertTriangle,
  BookOpenCheck,
  ClipboardList,
  Bot,
  ArrowRight,
  Clock,
} from "lucide-react";
import { api, Application, DashboardStats, SemanticSearchResponse } from "@/lib/api";
import { RiskBadge, StatusBadge } from "@/components/StatusBadge";
import { AppDetailModal } from "@/components/AppDetailModal";

const QUICK_QUERIES = [
  "công cụ gán nhãn ảnh Computer Vision nội bộ",
  "cài môi trường GPU CUDA và Python cho Computer Vision",
  "phần mềm nén file thay thế WinRAR",
  "công cụ test API không đồng bộ cloud",
];

export default function DashboardPage() {
  const router = useRouter();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [query, setQuery] = useState("");
  const [searching, setSearching] = useState(false);
  const [searchResult, setSearchResult] = useState<SemanticSearchResponse | null>(null);
  const [selectedApp, setSelectedApp] = useState<Application | null>(null);

  useEffect(() => {
    api.getDashboardStats().then(setStats).catch(() => {});
  }, []);

  const runSearch = async (qText: string) => {
    const clean = qText.trim();
    if (!clean) return;
    setQuery(clean);
    setSearching(true);
    try {
      const res = await api.aiSearchApps(clean);
      setSearchResult(res);
    } finally {
      setSearching(false);
    }
  };

  return (
    <div className="p-6 lg:p-8 max-w-7xl mx-auto space-y-7">
      {/* Hero Command Center */}
      <section className="relative overflow-hidden rounded-2xl border border-indigo-500/25 bg-gradient-to-br from-[#131d35] via-[#10182b] to-[#0d1929] p-6 lg:p-8 shadow-xl">
        <div className="max-w-3xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/15 border border-indigo-400/25 text-indigo-300 text-xs font-medium">
            <Sparkles className="h-3.5 w-3.5" />
            Tìm kiếm ngữ nghĩa AI & Hỏi đáp nội quy Whitelist
          </div>
          <h1 className="text-2xl lg:text-3xl font-bold text-white tracking-tight">
            Kiểm tra phần mềm được phép & nội quy triển khai trong vài giây
          </h1>
          <p className="text-sm text-slate-300 leading-relaxed">
            Nhập tên ứng dụng, nhu cầu công việc, hoặc câu hỏi về quy định cài đặt. Hệ thống kết hợp
            truy vấn trực tiếp Whitelist DB và trích dẫn điều khoản nội quy chính thức.
          </p>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              runSearch(query);
            }}
            className="flex flex-col sm:flex-row gap-2.5 pt-1"
          >
            <div className="relative flex-1">
              <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="VD: Phần mềm thay thế WinRAR, cài Docker Desktop cần nội quy gì..."
                className="w-full pl-10 pr-4 py-3 rounded-xl bg-slate-950/90 border border-slate-700/80 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:border-indigo-400"
              />
            </div>
            <button
              type="submit"
              disabled={searching}
              className="px-5 py-3 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition flex items-center justify-center gap-2 shrink-0 cursor-pointer"
            >
              <Sparkles className="h-4 w-4" />
              {searching ? "Đang phân tích..." : "Phân tích AI"}
            </button>
            <button
              type="button"
              onClick={() =>
                router.push(`/copilot${query.trim() ? `?q=${encodeURIComponent(query.trim())}` : ""}`)
              }
              className="px-4 py-3 rounded-xl bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 text-sm font-medium transition flex items-center justify-center gap-2 shrink-0 cursor-pointer"
            >
              <Bot className="h-4 w-4" />
              Hỏi AI Copilot
            </button>
          </form>

          <div className="flex flex-wrap items-center gap-2 pt-1">
            <span className="text-xs text-slate-400">Thử nhanh:</span>
            {QUICK_QUERIES.map((q) => (
              <button
                key={q}
                onClick={() => runSearch(q)}
                className="text-xs px-2.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700/80 text-slate-300 border border-slate-700/60 transition cursor-pointer"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Live AI Search Results */}
      {searchResult && (
        <section className="rounded-2xl border border-sky-500/30 bg-[#111a2e] p-5 space-y-4">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div className="space-y-1">
              <div className="flex items-center gap-2 text-xs font-semibold text-sky-300 uppercase tracking-wider">
                <Sparkles className="h-3.5 w-3.5" />
                Phân tích ngữ nghĩa AI cho: &ldquo;{searchResult.query}&rdquo;
              </div>
              <p className="text-sm text-slate-200">{searchResult.ai_summary}</p>
            </div>
            <Link
              href={`/copilot?q=${encodeURIComponent(searchResult.query)}`}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-medium text-white shrink-0"
            >
              Hỏi sâu hơn về nội quy cài đặt <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          {searchResult.results.length > 0 && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
              {searchResult.results.map(({ app, match_reasons }) => (
                <div
                  key={app.id}
                  onClick={() => setSelectedApp(app)}
                  className="p-4 rounded-xl bg-slate-900/90 border border-slate-800 hover:border-indigo-500/50 cursor-pointer transition space-y-2.5"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="font-semibold text-white text-sm">{app.name}</h3>
                      <p className="text-xs text-slate-400">
                        {app.vendor} · {app.category}
                      </p>
                    </div>
                    <StatusBadge status={app.status} />
                  </div>
                  <p className="text-xs text-slate-300 line-clamp-2">{app.description}</p>
                  <div className="flex flex-wrap gap-1.5">
                    <RiskBadge level={app.risk_level} />
                    {match_reasons.slice(0, 1).map((r, i) => (
                      <span
                        key={i}
                        className="text-[11px] px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-300 border border-indigo-500/20"
                      >
                        {r}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}

          {searchResult.related_policy_snippets.length > 0 && (
            <div className="pt-2 border-t border-slate-800/80 space-y-2">
              <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
                Điều khoản nội quy liên quan được trích xuất
              </h4>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                {searchResult.related_policy_snippets.map((sn, i) => (
                  <div
                    key={i}
                    className="p-3 rounded-xl bg-slate-950/70 border border-slate-800 space-y-1"
                  >
                    <div className="text-[11px] font-mono text-indigo-300">
                      [{sn.policy_code} | {sn.section_ref}]
                    </div>
                    <p className="text-xs text-slate-300 line-clamp-3">{sn.excerpt}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      {/* KPI Metrics */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-5 rounded-2xl bg-[#111827] border border-slate-800/90 space-y-2">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Tổng ứng dụng quản lý</span>
            <ShieldCheck className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="text-3xl font-bold text-white">{stats?.total_apps ?? "—"}</div>
          <div className="text-xs text-slate-400 flex gap-2 flex-wrap">
            <span className="text-emerald-400">{stats?.approved_apps ?? 0} Approved</span>
            <span>·</span>
            <span className="text-amber-400">{stats?.conditional_apps ?? 0} Conditional</span>
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-[#111827] border border-slate-800/90 space-y-2">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Hạn chế & Bị cấm</span>
            <AlertTriangle className="h-4 w-4 text-rose-400" />
          </div>
          <div className="text-3xl font-bold text-white">
            {stats ? stats.restricted_apps + stats.blocked_apps : "—"}
          </div>
          <div className="text-xs text-slate-400 flex gap-2">
            <span className="text-sky-400">{stats?.restricted_apps ?? 0} Restricted</span>
            <span>·</span>
            <span className="text-rose-400">{stats?.blocked_apps ?? 0} Blocked</span>
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-[#111827] border border-slate-800/90 space-y-2">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Nội quy & Quy định (AI)</span>
            <BookOpenCheck className="h-4 w-4 text-indigo-400" />
          </div>
          <div className="text-3xl font-bold text-white">{stats?.active_policies ?? "—"}</div>
          <div className="text-xs text-slate-400">
            {stats?.total_policy_chunks ?? 0} điều khoản đã lập chỉ mục
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-[#111827] border border-slate-800/90 space-y-2">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Yêu cầu chờ duyệt</span>
            <ClipboardList className="h-4 w-4 text-amber-400" />
          </div>
          <div className="text-3xl font-bold text-white">{stats?.pending_requests ?? "—"}</div>
          <div className="text-xs text-slate-400">
            AI Engine: <span className="text-emerald-300 font-mono">{stats?.effective_ai_provider ?? "..."}</span>
          </div>
        </div>
      </section>

      {/* Quick Actions & Recent Audit Trail */}
      <section className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1 space-y-3">
          <h2 className="text-sm font-semibold text-slate-200 uppercase tracking-wider">
            Lối tắt nghiệp vụ
          </h2>
          <div className="space-y-2.5">
            {[
              {
                href: "/copilot",
                title: "Hỏi AI về nội quy triển khai",
                desc: "Sinh checklist cài đặt & trích dẫn điều khoản bảo mật",
                accent: "border-indigo-500/30 hover:border-indigo-400/60",
              },
              {
                href: "/catalog",
                title: "Quản lý danh mục Whitelist",
                desc: "Xem phiên bản, SHA-256 và xuất file AppLocker/Intune",
                accent: "border-emerald-500/30 hover:border-emerald-400/60",
              },
              {
                href: "/policies",
                title: "Tải lên văn bản nội quy mới",
                desc: "Hỗ trợ PDF/DOCX/MD, tự tách Điều/Khoản & quét xung đột",
                accent: "border-sky-500/30 hover:border-sky-400/60",
              },
              {
                href: "/requests",
                title: "Duyệt yêu cầu cài phần mềm",
                desc: "Xem báo cáo AI đánh giá rủi ro & phần mềm thay thế",
                accent: "border-amber-500/30 hover:border-amber-400/60",
              },
            ].map((card) => (
              <Link
                key={card.href}
                href={card.href}
                className={`block p-4 rounded-xl bg-[#111827] border ${card.accent} transition`}
              >
                <div className="font-semibold text-sm text-white flex items-center justify-between">
                  {card.title}
                  <ArrowRight className="h-4 w-4 text-slate-400" />
                </div>
                <p className="text-xs text-slate-400 mt-1">{card.desc}</p>
              </Link>
            ))}
          </div>
        </div>

        <div className="lg:col-span-2 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-200 uppercase tracking-wider">
              Nhật ký hoạt động gần đây (Audit Trail)
            </h2>
            <Link href="/settings" className="text-xs text-indigo-400 hover:underline">
              Xem toàn bộ
            </Link>
          </div>
          <div className="rounded-2xl bg-[#111827] border border-slate-800 divide-y divide-slate-800/80">
            {(stats?.recent_audits || []).length === 0 ? (
              <div className="p-6 text-xs text-slate-400">Chưa có bản ghi nhật ký nào.</div>
            ) : (
              stats!.recent_audits.slice(0, 7).map((log) => (
                <div key={log.id} className="p-3.5 flex items-start justify-between gap-4">
                  <div className="space-y-0.5">
                    <div className="flex items-center gap-2">
                      <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-800 text-sky-300 border border-slate-700">
                        {log.action}
                      </span>
                      <span className="text-xs font-medium text-slate-300">{log.actor}</span>
                    </div>
                    <p className="text-xs text-slate-300">{log.summary}</p>
                  </div>
                  <span className="text-[11px] text-slate-500 flex items-center gap-1 shrink-0">
                    <Clock className="h-3 w-3" />
                    {new Date(log.created_at).toLocaleTimeString("vi-VN", {
                      hour: "2-digit",
                      minute: "2-digit",
                    })}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>
      </section>

      <AppDetailModal app={selectedApp} onClose={() => setSelectedApp(null)} />
    </div>
  );
}
