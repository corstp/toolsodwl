"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Bot,
  ShieldCheck,
  BookOpenCheck,
  ClipboardCheck,
  Settings2,
  Sparkles,
} from "lucide-react";

const NAV_ITEMS = [
  { href: "/", label: "Tổng quan & Tra cứu", icon: LayoutDashboard },
  { href: "/copilot", label: "Trợ lý AI Nội quy", icon: Bot, highlight: true },
  { href: "/catalog", label: "Danh mục Whitelist", icon: ShieldCheck },
  { href: "/policies", label: "Nội quy & SOP", icon: BookOpenCheck },
  { href: "/requests", label: "Yêu cầu & Phê duyệt", icon: ClipboardCheck },
  { href: "/settings", label: "Cấu hình AI & Audit", icon: Settings2 },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 shrink-0 border-r border-slate-800/80 bg-[#0d1424] flex flex-col min-h-screen">
      <div className="p-5 border-b border-slate-800/80">
        <Link href="/" className="flex items-center gap-3 group">
          <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-indigo-500 via-sky-500 to-emerald-400 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <ShieldCheck className="h-5 w-5 text-white" />
          </div>
          <div>
            <div className="font-bold text-base tracking-tight text-white flex items-center gap-1.5">
              WhatYouCan
              <span className="text-[10px] font-semibold uppercase px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-400/20">
                AI
              </span>
            </div>
            <p className="text-xs text-slate-400">Whitelist & Policy Copilot</p>
          </div>
        </Link>
      </div>

      <nav className="flex-1 p-3 space-y-1">
        {NAV_ITEMS.map((item) => {
          const active = pathname === item.href || (item.href !== "/" && pathname.startsWith(item.href));
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                active
                  ? "bg-indigo-600/20 text-indigo-200 border border-indigo-500/30 shadow-sm"
                  : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/60 border border-transparent"
              }`}
            >
              <Icon className={`h-4 w-4 ${active ? "text-indigo-400" : "text-slate-400"}`} />
              <span className="flex-1">{item.label}</span>
              {item.highlight && (
                <Sparkles className="h-3.5 w-3.5 text-emerald-400" />
              )}
            </Link>
          );
        })}
      </nav>

      <div className="p-4 m-3 rounded-xl bg-slate-900/90 border border-slate-800/80 text-xs text-slate-400 space-y-1.5">
        <div className="flex items-center gap-2 text-slate-200 font-medium">
          <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
          Agentic RAG Grounding
        </div>
        <p className="leading-relaxed text-[11px] text-slate-400">
          Kết hợp Whitelist DB thời gian thực & trích dẫn điều khoản nội quy.
        </p>
      </div>
    </aside>
  );
}
