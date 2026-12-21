"use client";

import { useEffect, useState } from "react";
import { Settings2, Cpu, ShieldCheck, Save, CheckCircle2, History } from "lucide-react";
import { api, AIProviderStatus, AuditLog } from "@/lib/api";

export default function SettingsPage() {
  const [aiStatus, setAiStatus] = useState<AIProviderStatus | null>(null);
  const [audits, setAudits] = useState<AuditLog[]>([]);
  const [saved, setSaved] = useState(false);

  const [form, setForm] = useState({
    ai_provider: "auto",
    gemini_api_key: "",
    gemini_model: "gemini-2.5-flash",
    openai_api_key: "",
    openai_base_url: "https://api.openai.com/v1",
    openai_model: "gpt-4o-mini",
    ollama_base_url: "http://localhost:11434",
    ollama_model: "qwen2.5:7b",
  });

  const loadAll = async () => {
    const [cfg, logs] = await Promise.all([api.getAISettings(), api.getAuditLogs(40)]);
    setAiStatus(cfg);
    setAudits(logs);
    setForm((prev) => ({
      ...prev,
      ai_provider: cfg.configured_provider,
      gemini_model: cfg.gemini_model,
      openai_base_url: cfg.openai_base_url,
      openai_model: cfg.openai_model,
      ollama_base_url: cfg.ollama_base_url,
      ollama_model: cfg.ollama_model,
    }));
  };

  useEffect(() => {
    loadAll().catch(() => {});
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    const updated = await api.updateAISettings({
      ai_provider: form.ai_provider,
      gemini_api_key: form.gemini_api_key || undefined,
      gemini_model: form.gemini_model,
      openai_api_key: form.openai_api_key || undefined,
      openai_base_url: form.openai_base_url,
      openai_model: form.openai_model,
      ollama_base_url: form.ollama_base_url,
      ollama_model: form.ollama_model,
    });
    setAiStatus(updated);
    setSaved(true);
    setTimeout(() => setSaved(false), 2500);
    const logs = await api.getAuditLogs(40);
    setAudits(logs);
  };

  return (
    <div className="p-6 lg:p-8 max-w-6xl mx-auto space-y-7">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2.5">
          <Settings2 className="h-6 w-6 text-sky-400" />
          Cấu hình AI Engine & Nhật ký Kiểm toán (Audit Trail)
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Chuyển đổi linh hoạt giữa chế độ RAG nội bộ không cần API Key, Cloud LLM (Gemini/OpenAI) hoặc Local LLM (Ollama) cho mạng nội bộ bảo mật.
        </p>
      </div>

      {/* AI Provider Config */}
      <form
        onSubmit={handleSave}
        className="rounded-2xl bg-[#111827] border border-slate-800 p-6 space-y-5"
      >
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-4">
          <div className="flex items-center gap-2.5">
            <Cpu className="h-5 w-5 text-indigo-400" />
            <div>
              <h2 className="text-base font-bold text-white">Nhà cung cấp AI Copilot</h2>
              <p className="text-xs text-slate-400">
                Đang hoạt động:{" "}
                <span className="font-mono text-emerald-300">{aiStatus?.effective_provider || "..."}</span>
              </p>
            </div>
          </div>
          {saved && (
            <span className="inline-flex items-center gap-1.5 text-xs text-emerald-300 bg-emerald-500/15 border border-emerald-500/30 px-3 py-1 rounded-full">
              <CheckCircle2 className="h-3.5 w-3.5" /> Đã lưu cấu hình
            </span>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="md:col-span-2">
            <label className="text-xs text-slate-400 block mb-1.5">Chế độ AI Engine</label>
            <select
              value={form.ai_provider}
              onChange={(e) => setForm({ ...form, ai_provider: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white"
            >
              <option value="auto">Tự động (Auto — ưu tiên API Key nếu có, mặc định Grounded Local)</option>
              <option value="grounded_local">Grounded Local RAG (100% nội bộ, không cần API Key, chống ảo giác tuyệt đối)</option>
              <option value="gemini">Google Gemini API (Cloud Enterprise)</option>
              <option value="openai">OpenAI / Azure OpenAI Compatible API</option>
              <option value="ollama">Ollama Local LLM (Chạy On-premise bảo mật tối đa)</option>
            </select>
          </div>

          <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 space-y-3">
            <h3 className="text-xs font-bold text-sky-300 uppercase">Google Gemini</h3>
            <div>
              <label className="text-[11px] text-slate-400 block mb-1">
                Gemini API Key {aiStatus?.gemini_configured ? "(Đã cấu hình)" : "(Chưa đặt)"}
              </label>
              <input
                type="password"
                value={form.gemini_api_key}
                onChange={(e) => setForm({ ...form, gemini_api_key: e.target.value })}
                placeholder="Nhập API key mới để cập nhật..."
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white"
              />
            </div>
            <div>
              <label className="text-[11px] text-slate-400 block mb-1">Model</label>
              <input
                value={form.gemini_model}
                onChange={(e) => setForm({ ...form, gemini_model: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white font-mono"
              />
            </div>
          </div>

          <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 space-y-3">
            <h3 className="text-xs font-bold text-emerald-300 uppercase">Ollama (On-Premise Private AI)</h3>
            <div>
              <label className="text-[11px] text-slate-400 block mb-1">Ollama Base URL</label>
              <input
                value={form.ollama_base_url}
                onChange={(e) => setForm({ ...form, ollama_base_url: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white font-mono"
              />
            </div>
            <div>
              <label className="text-[11px] text-slate-400 block mb-1">Local Model</label>
              <input
                value={form.ollama_model}
                onChange={(e) => setForm({ ...form, ollama_model: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white font-mono"
              />
            </div>
          </div>

          <div className="md:col-span-2 p-4 rounded-xl bg-slate-950/60 border border-slate-800 grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label className="text-[11px] text-slate-400 block mb-1">
                OpenAI-Compatible API Key {aiStatus?.openai_configured ? "(Đã cấu hình)" : ""}
              </label>
              <input
                type="password"
                value={form.openai_api_key}
                onChange={(e) => setForm({ ...form, openai_api_key: e.target.value })}
                placeholder="sk-..."
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white"
              />
            </div>
            <div>
              <label className="text-[11px] text-slate-400 block mb-1">Base URL</label>
              <input
                value={form.openai_base_url}
                onChange={(e) => setForm({ ...form, openai_base_url: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white font-mono"
              />
            </div>
            <div>
              <label className="text-[11px] text-slate-400 block mb-1">Model</label>
              <input
                value={form.openai_model}
                onChange={(e) => setForm({ ...form, openai_model: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white font-mono"
              />
            </div>
          </div>
        </div>

        <div className="flex items-center justify-between pt-2">
          <div className="flex items-center gap-2 text-xs text-slate-400">
            <ShieldCheck className="h-4 w-4 text-emerald-400" />
            Nếu gọi LLM bên ngoài gặp lỗi kết nối, hệ thống tự động fallback an toàn về Grounded Local RAG.
          </div>
          <button
            type="submit"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white cursor-pointer"
          >
            <Save className="h-4 w-4" />
            Lưu cấu hình AI
          </button>
        </div>
      </form>

      {/* Audit Trail */}
      <section className="rounded-2xl bg-[#111827] border border-slate-800 overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-800 flex items-center gap-2">
          <History className="h-4 w-4 text-indigo-400" />
          <h2 className="text-sm font-bold text-white">Nhật ký Kiểm toán Hệ thống (ISO 27001 Audit Trail)</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900/70 text-slate-400 border-b border-slate-800">
              <tr>
                <th className="px-4 py-3">Thời gian</th>
                <th className="px-4 py-3">Hành động</th>
                <th className="px-4 py-3">Người thực hiện</th>
                <th className="px-4 py-3">Nội dung chi tiết</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {audits.map((a) => (
                <tr key={a.id} className="hover:bg-slate-900/40">
                  <td className="px-4 py-3 text-slate-400 whitespace-nowrap font-mono">
                    {new Date(a.created_at).toLocaleString("vi-VN")}
                  </td>
                  <td className="px-4 py-3">
                    <span className="font-mono text-[11px] px-2 py-0.5 rounded bg-slate-800 text-sky-300 border border-slate-700">
                      {a.action}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-slate-200 font-medium whitespace-nowrap">{a.actor}</td>
                  <td className="px-4 py-3 text-slate-300">{a.summary}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
