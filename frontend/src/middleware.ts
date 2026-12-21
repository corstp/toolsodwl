import { NextRequest, NextResponse } from "next/server";

function normalizeIp(raw: string): string {
  const cleaned = raw.trim().replace(/^::ffff:/i, "");
  // Strip port if present on IPv4 (e.g. 1.2.3.4:12345)
  if (/^\d{1,3}(\.\d{1,3}){3}:\d+$/.test(cleaned)) {
    return cleaned.split(":")[0];
  }
  return cleaned;
}

function isLocalOrPrivateIp(ip: string): boolean {
  if (!ip) return false;
  if (ip === "127.0.0.1" || ip === "::1" || ip === "localhost") return true;
  if (ip.startsWith("10.") || ip.startsWith("192.168.")) return true;
  const m = ip.match(/^172\.(\d+)\./);
  if (m) {
    const second = Number(m[1]);
    if (second >= 16 && second <= 31) return true;
  }
  return false;
}

function getClientIp(req: NextRequest): string {
  const vercelForwarded = req.headers.get("x-vercel-forwarded-for");
  if (vercelForwarded) {
    return normalizeIp(vercelForwarded.split(",")[0]);
  }
  const forwarded = req.headers.get("x-forwarded-for");
  if (forwarded) {
    return normalizeIp(forwarded.split(",")[0]);
  }
  const realIp = req.headers.get("x-real-ip");
  if (realIp) {
    return normalizeIp(realIp);
  }
  return "";
}

function forbiddenResponse(clientIp: string): NextResponse {
  const html = `<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>403 — Truy cập bị giới hạn | WhatYouCan</title>
  <style>
    body { margin:0; min-height:100vh; display:flex; align-items:center; justify-content:center;
      background:#0b1120; color:#e2e8f0; font-family:Inter,system-ui,sans-serif; padding:24px; }
    .card { max-width:480px; width:100%; background:#111827; border:1px solid rgba(244,63,94,.35);
      border-radius:16px; padding:28px; box-shadow:0 20px 50px rgba(0,0,0,.45); }
    .badge { display:inline-block; font-size:12px; font-weight:600; color:#fda4af;
      background:rgba(244,63,94,.15); border:1px solid rgba(244,63,94,.35);
      padding:4px 10px; border-radius:999px; margin-bottom:12px; }
    h1 { margin:0 0 8px; font-size:20px; color:#fff; }
    p { margin:0 0 12px; font-size:14px; line-height:1.6; color:#94a3b8; }
    code { background:#020617; color:#38bdf8; padding:2px 6px; border-radius:6px; font-size:12px; }
  </style>
</head>
<body>
  <div class="card">
    <div class="badge">403 Forbidden · IP Restricted</div>
    <h1>Truy cập bị giới hạn theo địa chỉ IP</h1>
    <p>Trang Danh mục Whitelist này chỉ cho phép truy cập từ mạng local đã được cấp phép.</p>
    <p>IP hiện tại của bạn: <code>${clientIp || "unknown"}</code></p>
  </div>
</body>
</html>`;
  return new NextResponse(html, {
    status: 403,
    headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" },
  });
}

export function middleware(req: NextRequest) {
  const { pathname } = req.nextUrl;

  // 1. Enforce IP Allowlist whenever ALLOWED_IPS is configured
  const allowedIpsRaw = (process.env.ALLOWED_IPS || "").trim();
  if (allowedIpsRaw) {
    const allowedSet = new Set(
      allowedIpsRaw
        .split(",")
        .map((s) => normalizeIp(s))
        .filter(Boolean)
    );
    const clientIp = getClientIp(req);
    const isAllowed = isLocalOrPrivateIp(clientIp) || allowedSet.has(clientIp);
    if (!isAllowed) {
      return forbiddenResponse(clientIp);
    }
  }

  // 2. Enforce Whitelist-Only mode (publicly expose ONLY /catalog)
  if (process.env.NEXT_PUBLIC_WHITELIST_ONLY === "true") {
    if (pathname === "/") {
      const url = req.nextUrl.clone();
      url.pathname = "/catalog";
      return NextResponse.redirect(url);
    }
    if (pathname.startsWith("/api/")) {
      return NextResponse.json(
        { detail: "Disabled in Whitelist-Only public mode." },
        { status: 403 }
      );
    }
    if (!pathname.startsWith("/catalog")) {
      const url = req.nextUrl.clone();
      url.pathname = "/catalog";
      return NextResponse.redirect(url);
    }
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico|robots.txt).*)"],
};
