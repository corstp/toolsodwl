"use client";

import { Suspense, useEffect, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import {
  Bot,
  Send,
  Plus,
  BookOpen,
  CheckSquare,
  ShieldCheck,
  ThumbsUp,
  ThumbsDown,
  Copy,
  Check,
  Trash2,
  Sparkles,
} from "lucide-react";
import { api, ChatMessage, ChatSession } from "@/lib/api";
import { MarkdownRenderer } from "@/components/MarkdownRenderer";
import { POLICY_LABEL_META, PolicyLabelBadge, StatusBadge } from "@/components/StatusBadge";

const STARTER_PROMPTS = [
  "Triển khai Docker Desktop trên Windows cho team Dev cần tuân thủ nội quy và cài đặt những bước gì?",
  "Tôi có được cài Postman không? Nếu dùng thì cần cấu hình bảo mật gì hoặc dùng phần mềm nào thay thế?",
  "Công ty có cho phép cài WinRAR hay AnyDesk không? Quy định xử lý thế nào?",
  "Quy định về quản lý mật khẩu và kiểm tra chữ ký số SHA-256 khi cài phần mềm là gì?",
];

function CopilotContent() {
  const searchParams = useSearchParams();
  const initialQ = searchParams.get("q");

  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [selectedAssistantMsg, setSelectedAssistantMsg] = useState<ChatMessage | null>(null);

  const [question, setQuestion] = useState("");
  const [userRole, setUserRole] = useState<"employee" | "it_ops" | "security">("it_ops");
  const [department, setDepartment] = useState("Engineering");
  const [osPlatform, setOsPlatform] = useState<string>("");
  const [sending, setSending] = useState(false);

  const [checkedSteps, setCheckedSteps] = useState<Record<string, boolean>>({});
  const [copiedChecklist, setCopiedChecklist] = useState(false);
  const initialAskedRef = useRef(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  const loadSessions = async () => {
    const data = await api.listChatSessions();
    setSessions(data);
    return data;
  };

  useEffect(() => {
    loadSessions().catch(() => {});
  }, []);

  useEffect(() => {
    if (initialQ && !initialAskedRef.current) {
      initialAskedRef.current = true;
      handleSend(initialQ);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialQ]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const selectSession = async (sessionId: string) => {
    const sess = await api.getChatSession(sessionId);
    setActiveSessionId(sess.id);
    setMessages(sess.messages);
    const lastAssistant = [...sess.messages].reverse().find((m) => m.role === "assistant") || null;
    setSelectedAssistantMsg(lastAssistant);
    setCheckedSteps({});
  };

  const startNewChat = () => {
    setActiveSessionId(null);
    setMessages([]);
    setSelectedAssistantMsg(null);
    setCheckedSteps({});
  };

  const handleDeleteSession = async (id: string) => {
    await api.deleteChatSession(id);
    if (activeSessionId === id) startNewChat();
    loadSessions();
  };

  const handleSend = async (customText?: string) => {
    const text = (customText ?? question).trim();
    if (!text || sending) return;
    setQuestion("");
    setSending(true);
    try {
      const res = await api.askCopilot({
        question: text,
        session_id: activeSessionId,
        user_role: userRole,
        department,
        os_platform: osPlatform || null,
      });
      setActiveSessionId(res.session_id);
      setMessages((prev) => [...prev, res.user_message, res.assistant_message]);
      setSelectedAssistantMsg(res.assistant_message);
      setCheckedSteps({});
      await loadSessions();
    } catch (err) {
      alert(`Lỗi gọi AI Copilot: ${err instanceof Error ? err.message : "Unknown"}`);
    } finally {
      setSending(false);
    }
  };

  const handleFeedback = async (msgId: string, feedback: "up" | "down") => {
    const updated = await api.sendChatFeedback(msgId, feedback);
    setMessages((prev) => prev.map((m) => (m.id === msgId ? updated : m)));
    if (selectedAssistantMsg?.id === msgId) setSelectedAssistantMsg(updated);
  };

  const copyChecklist = async () => {
    if (!selectedAssistantMsg?.checklist.length) return;
    const md = selectedAssistantMsg.checklist
      .map((item, idx) => `- [${checkedSteps[`${selectedAssistantMsg.id}-${idx}`] ? "x" : " "}] ${item}`)
      .join("\n");
    await navigator.clipboard.writeText(md);
    setCopiedChecklist(true);
    setTimeout(() => setCopiedChecklist(false), 1800);
  };

  return (
    <div className="h-screen flex flex-col lg:flex-row overflow-hidden">
      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col min-w-0 border-r border-slate-800/80">
        {/* Top Context Toolbar */}
        <header className="px-5 py-3.5 border-b border-slate-800 bg-[#0f172a] flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="h-8 w-8 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center">
              <Bot className="h-4 w-4 text-indigo-400" />
            </div>
            <div>
              <h1 className="text-sm font-bold text-white">Trợ lý AI Nội quy & Triển khai</h1>
              <p className="text-[11px] text-slate-400">
                Hỏi trực tiếp về phần mềm Whitelist, điều khoản nội quy và checklist cài đặt
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <select
              value={userRole}
              onChange={(e) => setUserRole(e.target.value as typeof userRole)}
              className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200"
              title="Vai trò người hỏi"
            >
              <option value="employee">Vai trò: Nhân viên</option>
              <option value="it_ops">Vai trò: IT Ops / Triển khai</option>
              <option value="security">Vai trò: Security Officer</option>
            </select>
            <select
              value={department}
              onChange={(e) => setDepartment(e.target.value)}
              className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200"
            >
              <option value="All">Phòng ban: Tất cả</option>
              <option value="Engineering">Engineering</option>
              <option value="DevOps">DevOps</option>
              <option value="QA">QA</option>
              <option value="Data">Data</option>
              <option value="Operations">Operations</option>
            </select>
            <select
              value={osPlatform}
              onChange={(e) => setOsPlatform(e.target.value)}
              className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200"
            >
              <option value="">HĐH: Tự động</option>
              <option value="windows">Windows</option>
              <option value="macos">macOS</option>
              <option value="linux">Linux</option>
            </select>
            <button
              onClick={startNewChat}
              className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-white border border-slate-700 cursor-pointer"
            >
              <Plus className="h-3.5 w-3.5" />
              Mới
            </button>
          </div>
        </header>

        {/* Session Pills Bar */}
        {sessions.length > 0 && (
          <div className="px-5 py-2 border-b border-slate-800/70 bg-slate-950/40 flex items-center gap-2 overflow-x-auto">
            <span className="text-[11px] text-slate-500 shrink-0">Lịch sử:</span>
            {sessions.slice(0, 8).map((s) => (
              <div
                key={s.id}
                className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs shrink-0 border transition ${
                  activeSessionId === s.id
                    ? "bg-indigo-500/20 text-indigo-200 border-indigo-500/40"
                    : "bg-slate-900/70 text-slate-400 border-slate-800 hover:text-slate-200"
                }`}
              >
                <button
                  onClick={() => selectSession(s.id)}
                  className="max-w-[160px] truncate cursor-pointer"
                >
                  {s.title}
                </button>
                <button
                  onClick={() => handleDeleteSession(s.id)}
                  className="text-slate-500 hover:text-rose-400 cursor-pointer"
                  title="Xóa hội thoại"
                >
                  <Trash2 className="h-3 w-3" />
                </button>
              </div>
            ))}
          </div>
        )}

        {/* Messages Scroll Area */}
        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {messages.length === 0 ? (
            <div className="max-w-2xl mx-auto py-8 space-y-6">
              <div className="text-center space-y-2">
                <div className="mx-auto h-12 w-12 rounded-2xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center">
                  <Sparkles className="h-6 w-6 text-indigo-400" />
                </div>
                <h2 className="text-lg font-bold text-white">Bạn cần tra cứu nội quy hay hướng dẫn cài đặt gì?</h2>
                <p className="text-xs text-slate-400">
                  Mọi câu trả lời đều đối chiếu trực tiếp Whitelist DB và đính kèm trích dẫn điều khoản nội quy bên cột phải.
                </p>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {STARTER_PROMPTS.map((p) => (
                  <button
                    key={p}
                    onClick={() => handleSend(p)}
                    className="text-left p-3.5 rounded-xl bg-[#111827] hover:bg-slate-800/80 border border-slate-800 hover:border-indigo-500/40 text-xs text-slate-200 leading-relaxed transition cursor-pointer"
                  >
                    {p}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((msg) => {
              const isUser = msg.role === "user";
              const isSelected = selectedAssistantMsg?.id === msg.id;
              return (
                <div key={msg.id} className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
                  <div
                    onClick={() => !isUser && setSelectedAssistantMsg(msg)}
                    className={`max-w-[88%] rounded-2xl px-4 py-3.5 ${
                      isUser
                        ? "bg-indigo-600 text-white text-sm"
                        : `bg-[#111827] border cursor-pointer transition ${
                            isSelected
                              ? "border-indigo-500/60 shadow-lg shadow-indigo-500/5"
                              : "border-slate-800 hover:border-slate-700"
                          }`
                    }`}
                  >
                    {isUser ? (
                      <p className="whitespace-pre-wrap">{msg.content}</p>
                    ) : (
                      <div className="space-y-3">
                        <div className="flex items-center justify-between gap-3 text-[11px] text-slate-400 border-b border-slate-800/80 pb-2">
                          <span className="flex items-center gap-1.5 text-indigo-300 font-medium">
                            <Bot className="h-3.5 w-3.5" />
                            WhatYouCan Copilot
                          </span>
                          <span className="font-mono text-[10px] px-2 py-0.5 rounded bg-slate-900 border border-slate-800">
                            {msg.provider_used} · {msg.citations.length} trích dẫn
                          </span>
                        </div>
                        <MarkdownRenderer content={msg.content} />
                        <div className="flex items-center justify-between pt-2 border-t border-slate-800/70">
                          <span className="text-[11px] text-slate-500">
                            Nhấn để xem trích dẫn & checklist bên phải
                          </span>
                          <div className="flex items-center gap-1.5">
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                handleFeedback(msg.id, "up");
                              }}
                              className={`p-1 rounded hover:bg-slate-800 cursor-pointer ${
                                msg.feedback === "up" ? "text-emerald-400" : "text-slate-500"
                              }`}
                            >
                              <ThumbsUp className="h-3.5 w-3.5" />
                            </button>
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                handleFeedback(msg.id, "down");
                              }}
                              className={`p-1 rounded hover:bg-slate-800 cursor-pointer ${
                                msg.feedback === "down" ? "text-rose-400" : "text-slate-500"
                              }`}
                            >
                              <ThumbsDown className="h-3.5 w-3.5" />
                            </button>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              );
            })
          )}
          {sending && (
            <div className="flex justify-start">
              <div className="px-4 py-3 rounded-2xl bg-[#111827] border border-slate-800 text-xs text-slate-400 flex items-center gap-2">
                <span className="h-2 w-2 rounded-full bg-indigo-400 animate-ping" />
                Đang truy vấn Whitelist DB & đối chiếu điều khoản nội quy...
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        {/* Input Box */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          className="p-4 border-t border-slate-800 bg-[#0f172a]"
        >
          <div className="flex gap-2">
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Hỏi AI về phần mềm, nội quy bảo mật hoặc quy trình triển khai/cài đặt..."
              className="flex-1 px-4 py-3 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:border-indigo-400"
            />
            <button
              type="submit"
              disabled={sending || !question.trim()}
              className="px-5 py-3 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-sm font-semibold flex items-center gap-2 cursor-pointer"
            >
              <Send className="h-4 w-4" />
              Gửi
            </button>
          </div>
        </form>
      </div>

      {/* Right Column: Citation, Matched Apps & Interactive Deployment Checklist Panel */}
      <aside className="w-full lg:w-[400px] xl:w-[430px] shrink-0 bg-[#0d1424] overflow-y-auto p-5 space-y-5">
        <div className="flex items-center justify-between">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-300">
            Căn cứ nội quy & Hành động triển khai
          </h2>
          {selectedAssistantMsg && (
            <span className="text-[10px] font-mono text-indigo-300 bg-indigo-500/15 px-2 py-0.5 rounded border border-indigo-500/20">
              {selectedAssistantMsg.intent}
            </span>
          )}
        </div>

        {!selectedAssistantMsg ? (
          <div className="p-5 rounded-xl bg-slate-900/60 border border-slate-800 text-xs text-slate-400 leading-relaxed">
            Gửi một câu hỏi ở khung chat để xem:
            <ul className="list-disc pl-4 mt-2 space-y-1">
              <li>Trạng thái Whitelist theo thời gian thực từ CSDL</li>
              <li>Checklist cài đặt & cấu hình bảo mật có thể tick chọn</li>
              <li>Trích dẫn nguyên văn từng điều khoản nội quy</li>
            </ul>
          </div>
        ) : (
          <>
            {/* Matched Apps */}
            {selectedAssistantMsg.matched_apps.length > 0 && (
              <div className="space-y-2.5">
                <div className="flex items-center gap-1.5 text-xs font-semibold text-emerald-300">
                  <ShieldCheck className="h-4 w-4" />
                  Ứng dụng khớp từ Whitelist DB ({selectedAssistantMsg.matched_apps.length})
                </div>
                {selectedAssistantMsg.matched_apps.map((app) => (
                  <div
                    key={app.id}
                    className="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-2"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-sm text-white">{app.name}</span>
                      <StatusBadge status={app.status} />
                    </div>
                    <p className="text-[11px] text-slate-400">
                      {app.vendor} · Phòng ban: {app.allowed_departments.join(", ") || "Không"}
                    </p>
                    {app.versions[0]?.install_command && (
                      <pre className="p-2 rounded bg-black/50 text-[11px] font-mono text-emerald-300 overflow-x-auto">
                        {app.versions[0].install_command}
                      </pre>
                    )}
                    {app.alternatives.length > 0 && (
                      <div className="text-[11px] text-sky-300">
                        Thay thế hợp lệ:{" "}
                        {app.alternatives.map((a) => `${a.name} (${a.status})`).join(", ")}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}

            {/* Interactive Checklist */}
            {selectedAssistantMsg.checklist.length > 0 && (
              <div className="space-y-2.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-sky-300">
                    <CheckSquare className="h-4 w-4" />
                    Checklist triển khai / cài đặt
                  </div>
                  <button
                    onClick={copyChecklist}
                    className="inline-flex items-center gap-1 text-[11px] text-slate-300 hover:text-white px-2 py-1 rounded bg-slate-800 border border-slate-700 cursor-pointer"
                  >
                    {copiedChecklist ? (
                      <Check className="h-3 w-3 text-emerald-400" />
                    ) : (
                      <Copy className="h-3 w-3" />
                    )}
                    {copiedChecklist ? "Đã copy" : "Copy MD"}
                  </button>
                </div>
                <div className="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-2">
                  {selectedAssistantMsg.checklist.map((step, idx) => {
                    const key = `${selectedAssistantMsg.id}-${idx}`;
                    const checked = !!checkedSteps[key];
                    return (
                      <label
                        key={key}
                        className="flex items-start gap-2.5 text-xs text-slate-200 cursor-pointer select-none"
                      >
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() =>
                            setCheckedSteps((prev) => ({ ...prev, [key]: !prev[key] }))
                          }
                          className="mt-0.5 accent-indigo-500"
                        />
                        <span className={checked ? "line-through text-slate-500" : ""}>{step}</span>
                      </label>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Policy Citations */}
            <div className="space-y-2.5">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-indigo-300">
                <BookOpen className="h-4 w-4" />
                Trích dẫn điều khoản nội quy ({selectedAssistantMsg.citations.length})
              </div>
              {selectedAssistantMsg.citations.length === 0 ? (
                <p className="text-xs text-slate-500">Không có điều khoản trích dẫn trực tiếp.</p>
              ) : (
                selectedAssistantMsg.citations.map((cit, idx) => {
                  const lbl = cit.label_type && cit.label_type in POLICY_LABEL_META ? cit.label_type : "caution";
                  return (
                    <div
                      key={idx}
                      className={`p-3.5 rounded-xl border space-y-1.5 ${POLICY_LABEL_META[lbl].cardCls}`}
                    >
                      <div className="flex items-center justify-between gap-2 flex-wrap">
                        <div className="flex items-center gap-1.5 flex-wrap">
                          <PolicyLabelBadge label={lbl} size="xs" />
                          <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-slate-950/70 text-slate-200 border border-white/10">
                            {cit.policy_code} | {cit.section_ref}
                          </span>
                        </div>
                        <span className="text-[10px] text-slate-400">v{cit.policy_version}</span>
                      </div>
                      <p className="text-[11px] font-medium text-slate-200">{cit.policy_title}</p>
                      <p className="text-xs text-slate-300 leading-relaxed">{cit.excerpt}</p>
                    </div>
                  );
                })
              )}
            </div>
          </>
        )}
      </aside>
    </div>
  );
}

export default function CopilotPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-slate-400">Đang tải AI Copilot...</div>}>
      <CopilotContent />
    </Suspense>
  );
}
