"use client";

import React from "react";

function renderInline(text: string): React.ReactNode[] {
  // Highlight [CODE | Điều ...] citations, **bold**, and `code`
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`|\[[A-Z]{2,}-[A-Z0-9\-]+[^\]]*\])/g);
  return parts.map((part, idx) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return (
        <strong key={idx} className="font-semibold text-white">
          {part.slice(2, -2)}
        </strong>
      );
    }
    if (part.startsWith("`") && part.endsWith("`")) {
      return (
        <code
          key={idx}
          className="px-1.5 py-0.5 rounded bg-slate-800 text-sky-300 font-mono text-[12px] border border-slate-700/70"
        >
          {part.slice(1, -1)}
        </code>
      );
    }
    if (/^\[[A-Z]{2,}-[A-Z0-9\-]+[^\]]*\]$/.test(part)) {
      return (
        <span
          key={idx}
          className="inline-flex items-center px-1.5 py-0.5 mx-0.5 rounded bg-indigo-500/20 text-indigo-200 border border-indigo-400/30 text-[11px] font-mono"
        >
          {part}
        </span>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

export function MarkdownRenderer({ content }: { content: string }) {
  const lines = content.split("\n");

  return (
    <div className="space-y-2 text-sm leading-relaxed text-slate-200">
      {lines.map((line, idx) => {
        const trimmed = line.trim();
        if (!trimmed) return <div key={idx} className="h-1" />;

        if (trimmed.startsWith("### ")) {
          return (
            <h3 key={idx} className="text-sm font-semibold text-sky-300 pt-2">
              {renderInline(trimmed.slice(4))}
            </h3>
          );
        }
        if (trimmed.startsWith("## ")) {
          return (
            <h2 key={idx} className="text-base font-semibold text-white pt-2">
              {renderInline(trimmed.slice(3))}
            </h2>
          );
        }
        if (trimmed.startsWith("# ")) {
          return (
            <h1 key={idx} className="text-lg font-bold text-white pt-1">
              {renderInline(trimmed.slice(2))}
            </h1>
          );
        }
        if (trimmed.startsWith("> ")) {
          return (
            <div
              key={idx}
              className="border-l-2 border-amber-400/70 bg-amber-500/10 px-3 py-2 rounded-r-lg text-amber-100 text-xs"
            >
              {renderInline(trimmed.slice(2))}
            </div>
          );
        }
        if (trimmed.startsWith("- [ ] ") || trimmed.startsWith("- [x] ")) {
          const checked = trimmed.startsWith("- [x] ");
          return (
            <div key={idx} className="flex items-start gap-2 pl-1">
              <span
                className={`mt-1 h-3.5 w-3.5 rounded border flex items-center justify-center shrink-0 text-[10px] ${
                  checked
                    ? "bg-emerald-500 border-emerald-400 text-white"
                    : "border-slate-500 bg-slate-900"
                }`}
              >
                {checked ? "✓" : ""}
              </span>
              <span>{renderInline(trimmed.slice(6))}</span>
            </div>
          );
        }
        if (trimmed.startsWith("- ")) {
          return (
            <div key={idx} className="flex items-start gap-2 pl-1">
              <span className="mt-2 h-1.5 w-1.5 rounded-full bg-indigo-400 shrink-0" />
              <span>{renderInline(trimmed.slice(2))}</span>
            </div>
          );
        }
        return <p key={idx}>{renderInline(trimmed)}</p>;
      })}
    </div>
  );
}
