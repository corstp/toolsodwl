"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import {
  X,
  ShieldCheck,
  BookOpen,
  Terminal,
  Download,
  Copy,
  Check,
  Bot,
  ExternalLink,
  Cpu,
} from "lucide-react";
import { api, Application, DeploymentExport, IS_WHITELIST_ONLY } from "@/lib/api";
import { RiskBadge, StatusBadge } from "./StatusBadge";

interface Props {
  app: Application | null;
  onClose: () => void;
}

export function AppDetailModal({ app, onClose }: Props) {
  const [tab, setTab] = useState<"overview" | "policies" | "versions" | "export">("overview");
  const [exportOs, setExportOs] = useState("windows");
  const [exportFormat, setExportFormat] = useState("markdown");
  const [exportData, setExportData] = useState<DeploymentExport | null>(null);
  const [loadingExport, setLoadingExport] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (app) {
      setTab("overview");
      setExportOs(app.versions[0]?.os_platform || "windows");
      setExportData(null);
    }
  }, [app]);

  useEffect(() => {
    if (!app || tab !== "export") return;
    let active = true;
    setLoadingExport(true);
    api
      .exportAppDeployment(app.id, exportOs, exportFormat)
      .then((res) => {
        if (active) setExportData(res);
      })
      .catch(() => {})
      .finally(() => {
        if (active) setLoadingExport(false);
      });
    return () => {
      active = false;
    };
  }, [app, tab, exportOs, exportFormat]);

  if (!app) return null;

  const handleCopy = async () => {
    if (!exportData) return;
    await navigator.clipboard.writeText(exportData.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const handleDownload = () => {
    if (!exportData) return;
    const blob = new Blob([exportData.content], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = exportData.filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  const askQuery = encodeURIComponent(
    `Triển khai và cài đặt ${app.name} cần tuân thủ những nội quy và bước cấu hình nào?`
  );

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-[#111827] border border-slate-700/80 rounded-2xl w-full max-w-4xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-800 flex items-start justify-between gap-4 bg-slate-900/60">
          <div className="space-y-1.5">
            <div className="flex items-center gap-2.5 flex-wrap">
              <h2 className="text-xl font-bold text-white">{app.name}</h2>
              <StatusBadge status={app.status} />
              <RiskBadge level={app.risk_level} />
            </div>
            <p className="text-xs text-slate-400">
              {app.vendor} · {app.category} · Bản quyền: {app.license_type}
            </p>
          </div>
          <div className="flex items-center gap-2">
            {!IS_WHITELIST_ONLY && (
              <Link
                href={`/copilot?q=${askQuery}`}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-medium transition"
              >
                <Bot className="h-3.5 w-3.5" />
                Hỏi AI về app này
              </Link>
            )}
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="px-6 pt-3 border-b border-slate-800 flex gap-2 bg-slate-900/30">
          {[
            { id: "overview", label: "Tổng quan", icon: ShieldCheck },
            { id: "policies", label: `Nội quy áp dụng (${app.policy_mappings.length})`, icon: BookOpen },
            { id: "versions", label: `Phiên bản & Cài đặt (${app.versions.length})`, icon: Cpu },
            { id: "export", label: "Xuất cấu hình IT Ops", icon: Terminal },
          ].map((t) => {
            const Icon = t.icon;
            const active = tab === t.id;
            return (
              <button
                key={t.id}
                onClick={() => setTab(t.id as typeof tab)}
                className={`flex items-center gap-1.5 px-3.5 py-2.5 text-xs font-medium border-b-2 transition ${
                  active
                    ? "border-indigo-400 text-indigo-300"
                    : "border-transparent text-slate-400 hover:text-slate-200"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {t.label}
              </button>
            );
          })}
        </div>

        {/* Body */}
        <div className="p-6 overflow-y-auto flex-1 space-y-5">
          {tab === "overview" && (
            <div className="space-y-4">
              <div className="p-4 rounded-xl bg-slate-900/70 border border-slate-800">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                  Mô tả ứng dụng
                </h3>
                <p className="text-sm text-slate-200 leading-relaxed">{app.description || "Chưa có mô tả."}</p>
              </div>

              <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/20">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-amber-300 mb-1.5">
                  Lưu ý sử dụng & Điều kiện phê duyệt
                </h3>
                <p className="text-sm text-amber-100 leading-relaxed">
                  {app.usage_notes || "Tuân thủ chính sách sử dụng phần mềm doanh nghiệp."}
                </p>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="p-4 rounded-xl bg-slate-900/70 border border-slate-800">
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
                    Phạm vi phòng ban được phép
                  </h3>
                  <div className="flex flex-wrap gap-1.5">
                    {(app.allowed_departments.length ? app.allowed_departments : ["Không được phép"]).map((d) => (
                      <span
                        key={d}
                        className="px-2.5 py-1 rounded-md bg-slate-800 text-slate-200 text-xs border border-slate-700"
                      >
                        {d}
                      </span>
                    ))}
                  </div>
                </div>
                <div className="p-4 rounded-xl bg-slate-900/70 border border-slate-800">
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
                    Từ khóa ngữ nghĩa AI (Tags)
                  </h3>
                  <div className="flex flex-wrap gap-1.5">
                    {app.tags.map((tag) => (
                      <span
                        key={tag}
                        className="px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-300 text-xs border border-indigo-500/20"
                      >
                        #{tag}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              {app.homepage_url && (
                <a
                  href={app.homepage_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 text-xs text-sky-400 hover:underline"
                >
                  Trang chủ nhà phát hành <ExternalLink className="h-3.5 w-3.5" />
                </a>
              )}
            </div>
          )}

          {tab === "policies" && (
            <div className="space-y-3">
              {app.policy_mappings.length === 0 ? (
                <p className="text-sm text-slate-400">
                  Ứng dụng này áp dụng các điều khoản nội quy phần mềm chung (IT-SEC-01 & IT-OPS-02).
                </p>
              ) : (
                app.policy_mappings.map((m) => (
                  <div
                    key={m.id}
                    className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 space-y-1.5"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-mono px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                        {m.policy_code} | {m.section_ref}
                      </span>
                      {m.is_mandatory && (
                        <span className="text-[11px] font-medium text-rose-300 bg-rose-500/10 border border-rose-500/20 px-2 py-0.5 rounded">
                          Bắt buộc
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-slate-400 font-medium">{m.policy_title}</p>
                    <p className="text-sm text-slate-100">{m.requirement_summary}</p>
                  </div>
                ))
              )}
            </div>
          )}

          {tab === "versions" && (
            <div className="space-y-4">
              {app.versions.length === 0 ? (
                <p className="text-sm text-slate-400">Chưa có cấu hình phiên bản chi tiết.</p>
              ) : (
                app.versions.map((v) => (
                  <div
                    key={v.id}
                    className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 space-y-3"
                  >
                    <div className="flex items-center justify-between flex-wrap gap-2">
                      <div className="flex items-center gap-2">
                        <span className="uppercase text-xs font-bold px-2.5 py-1 rounded bg-sky-500/15 text-sky-300 border border-sky-500/30">
                          {v.os_platform}
                        </span>
                        <span className="text-sm font-semibold text-white">
                          Phiên bản: {v.version_constraint}
                        </span>
                      </div>
                      <span className="text-xs text-slate-400">
                        Phương thức triển khai: <strong className="text-slate-200">{v.deploy_method}</strong>
                      </span>
                    </div>

                    {v.install_command && (
                      <div>
                        <p className="text-[11px] text-slate-400 mb-1">Lệnh cài đặt chuẩn:</p>
                        <pre className="p-2.5 rounded-lg bg-black/50 border border-slate-800 text-xs font-mono text-emerald-300 overflow-x-auto">
                          {v.install_command}
                        </pre>
                      </div>
                    )}

                    {(v.sha256_hash || v.publisher_signature) && (
                      <div className="grid grid-cols-1 gap-1.5 text-xs text-slate-400 bg-slate-950/60 p-3 rounded-lg border border-slate-800/80">
                        {v.publisher_signature && (
                          <div>
                            <span className="text-slate-500">Chữ ký số: </span>
                            <span className="font-mono text-slate-300">{v.publisher_signature}</span>
                          </div>
                        )}
                        {v.sha256_hash && (
                          <div className="truncate">
                            <span className="text-slate-500">SHA-256: </span>
                            <span className="font-mono text-slate-300">{v.sha256_hash}</span>
                          </div>
                        )}
                      </div>
                    )}

                    {v.install_checklist.length > 0 && (
                      <div>
                        <p className="text-xs font-semibold text-slate-300 mb-1.5">Checklist cài đặt:</p>
                        <ul className="space-y-1 text-xs text-slate-300 list-disc pl-5">
                          {v.install_checklist.map((c, i) => (
                            <li key={i}>{c}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {v.security_configs.length > 0 && (
                      <div>
                        <p className="text-xs font-semibold text-amber-300 mb-1.5">
                          Cấu hình bảo mật bắt buộc:
                        </p>
                        <ul className="space-y-1 text-xs text-amber-100/90 list-disc pl-5">
                          {v.security_configs.map((c, i) => (
                            <li key={i}>{c}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          )}

          {tab === "export" && (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/80 p-3.5 rounded-xl border border-slate-800">
                <div className="flex flex-wrap items-center gap-3">
                  <select
                    value={exportOs}
                    onChange={(e) => setExportOs(e.target.value)}
                    className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-200"
                  >
                    <option value="windows">Windows</option>
                    <option value="macos">macOS</option>
                    <option value="linux">Linux</option>
                  </select>
                  <select
                    value={exportFormat}
                    onChange={(e) => setExportFormat(e.target.value)}
                    className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-200"
                  >
                    <option value="markdown">Checklist triển khai (Markdown)</option>
                    <option value="applocker_xml">Windows AppLocker Rule (XML Draft)</option>
                    <option value="intune_json">Microsoft Intune Template (JSON Draft)</option>
                    <option value="powershell">PowerShell Compliance Check (.ps1 Draft)</option>
                  </select>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={handleCopy}
                    disabled={!exportData}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 border border-slate-700"
                  >
                    {copied ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
                    {copied ? "Đã sao chép" : "Sao chép"}
                  </button>
                  <button
                    onClick={handleDownload}
                    disabled={!exportData}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs text-white font-medium"
                  >
                    <Download className="h-3.5 w-3.5" />
                    Tải tệp
                  </button>
                </div>
              </div>

              {loadingExport ? (
                <div className="p-8 text-center text-xs text-slate-400">Đang sinh cấu hình triển khai...</div>
              ) : (
                exportData && (
                  <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-slate-200 overflow-x-auto max-h-[420px] leading-relaxed">
                    {exportData.content}
                  </pre>
                )
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
