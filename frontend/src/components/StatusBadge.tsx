"use client";

import { AlertTriangle, Ban, ShieldAlert, ThumbsUp } from "lucide-react";
import type { PolicyLabelType } from "@/lib/api";

export const POLICY_LABEL_META: Record<
  PolicyLabelType,
  {
    key: PolicyLabelType;
    label: string;
    shortDesc: string;
    badgeCls: string;
    cardCls: string;
    accentBorderCls: string;
    bannerCls: string;
    iconColor: string;
  }
> = {
  prohibited: {
    key: "prohibited",
    label: "Prohibited",
    shortDesc: "Nghiêm cấm cài đặt hoặc thực hiện dưới mọi hình thức",
    badgeCls: "bg-rose-500/20 text-rose-200 border-rose-500/40",
    cardCls: "bg-rose-950/25 border-rose-500/30 border-l-4 border-l-rose-500",
    accentBorderCls: "border-l-4 border-l-rose-500",
    bannerCls: "bg-rose-500/12 border-rose-500/35 text-rose-100",
    iconColor: "text-rose-400",
  },
  warning: {
    key: "warning",
    label: "Warning",
    shortDesc: "Cảnh báo rủi ro bảo mật / dữ liệu cần đặc biệt chú ý",
    badgeCls: "bg-orange-500/20 text-orange-200 border-orange-500/40",
    cardCls: "bg-orange-950/20 border-orange-500/30 border-l-4 border-l-orange-500",
    accentBorderCls: "border-l-4 border-l-orange-500",
    bannerCls: "bg-orange-500/12 border-orange-500/35 text-orange-100",
    iconColor: "text-orange-400",
  },
  caution: {
    key: "caution",
    label: "Caution",
    shortDesc: "Cần kiểm tra kỹ điều kiện & cấu hình trước khi triển khai",
    badgeCls: "bg-amber-400/20 text-amber-200 border-amber-400/40",
    cardCls: "bg-amber-950/20 border-amber-400/30 border-l-4 border-l-amber-400",
    accentBorderCls: "border-l-4 border-l-amber-400",
    bannerCls: "bg-amber-400/12 border-amber-400/35 text-amber-100",
    iconColor: "text-amber-300",
  },
  recommended: {
    key: "recommended",
    label: "Recommended",
    shortDesc: "Chuẩn thực hành tốt nhất, khuyến nghị ưu tiên áp dụng",
    badgeCls: "bg-emerald-500/20 text-emerald-200 border-emerald-500/40",
    cardCls: "bg-emerald-950/20 border-emerald-500/30 border-l-4 border-l-emerald-500",
    accentBorderCls: "border-l-4 border-l-emerald-500",
    bannerCls: "bg-emerald-500/12 border-emerald-500/35 text-emerald-100",
    iconColor: "text-emerald-400",
  },
};

export const POLICY_LABEL_ORDER: PolicyLabelType[] = [
  "prohibited",
  "warning",
  "caution",
  "recommended",
];

export function PolicyLabelIcon({
  label,
  className = "h-3.5 w-3.5",
}: {
  label: string;
  className?: string;
}) {
  switch (label) {
    case "prohibited":
      return <Ban className={className} />;
    case "warning":
      return <AlertTriangle className={className} />;
    case "recommended":
      return <ThumbsUp className={className} />;
    default:
      return <ShieldAlert className={className} />;
  }
}

export function PolicyLabelBadge({
  label,
  size = "sm",
}: {
  label?: string;
  size?: "xs" | "sm" | "md";
}) {
  const key = (label as PolicyLabelType) in POLICY_LABEL_META ? (label as PolicyLabelType) : "caution";
  const meta = POLICY_LABEL_META[key];
  const sizeCls =
    size === "xs"
      ? "px-2 py-0.5 text-[10px] gap-1"
      : size === "md"
      ? "px-3 py-1 text-xs gap-1.5"
      : "px-2.5 py-0.5 text-[11px] gap-1";

  return (
    <span
      className={`inline-flex items-center rounded-full font-semibold border ${sizeCls} ${meta.badgeCls}`}
    >
      <PolicyLabelIcon label={key} className={size === "xs" ? "h-2.5 w-2.5" : "h-3 w-3"} />
      {meta.label}
    </span>
  );
}

export function StatusBadge({ status }: { status: string }) {
  const map: Record<string, { label: string; cls: string }> = {
    approved: {
      label: "Approved",
      cls: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
    },
    conditional: {
      label: "Conditional",
      cls: "bg-amber-500/15 text-amber-300 border-amber-500/30",
    },
    conditional_approved: {
      label: "Duyệt có ĐK",
      cls: "bg-amber-500/15 text-amber-300 border-amber-500/30",
    },
    restricted: {
      label: "Restricted",
      cls: "bg-sky-500/15 text-sky-300 border-sky-500/30",
    },
    blocked: {
      label: "Blocked",
      cls: "bg-rose-500/15 text-rose-300 border-rose-500/30",
    },
    rejected: {
      label: "Từ chối",
      cls: "bg-rose-500/15 text-rose-300 border-rose-500/30",
    },
    pending: {
      label: "Chờ duyệt",
      cls: "bg-indigo-500/15 text-indigo-300 border-indigo-500/30",
    },
    active: {
      label: "Đang hiệu lực",
      cls: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
    },
    draft: {
      label: "Bản nháp",
      cls: "bg-slate-500/15 text-slate-300 border-slate-500/30",
    },
    archived: {
      label: "Lưu trữ",
      cls: "bg-slate-600/15 text-slate-400 border-slate-600/30",
    },
  };

  const item = map[status.toLowerCase()] || {
    label: status,
    cls: "bg-slate-700/40 text-slate-300 border-slate-600/40",
  };

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${item.cls}`}
    >
      {item.label}
    </span>
  );
}

export function RiskBadge({ level }: { level: string }) {
  const map: Record<string, { label: string; cls: string }> = {
    low: { label: "Rủi ro Thấp", cls: "text-emerald-300 bg-emerald-500/10 border-emerald-500/20" },
    medium: { label: "Rủi ro TB", cls: "text-amber-300 bg-amber-500/10 border-amber-500/20" },
    high: { label: "Rủi ro Cao", cls: "text-orange-300 bg-orange-500/10 border-orange-500/20" },
    critical: { label: "Nghiêm trọng", cls: "text-rose-300 bg-rose-500/10 border-rose-500/20" },
  };
  const item = map[level.toLowerCase()] || {
    label: level,
    cls: "text-slate-300 bg-slate-700/30 border-slate-600/30",
  };
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-md text-[11px] font-medium border ${item.cls}`}>
      {item.label}
    </span>
  );
}
