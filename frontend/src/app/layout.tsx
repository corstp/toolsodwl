import type { Metadata } from "next";
import { Be_Vietnam_Pro } from "next/font/google";
import "./globals.css";
import { Sidebar } from "@/components/Sidebar";

const beVietnamPro = Be_Vietnam_Pro({
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-vietnam",
  display: "swap",
});

export const metadata: Metadata = {
  title: "WhatYouCan — Quản lý Ứng dụng Whitelist & Trợ lý AI Nội quy",
  description:
    "Nền tảng quản lý phần mềm Whitelist, tìm kiếm phân tích bằng AI và hỏi đáp trực tiếp về nội quy triển khai/cài đặt.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="vi" className={beVietnamPro.variable}>
      <body className={`${beVietnamPro.className} antialiased bg-[#0b1120] text-slate-100`}>
        <div className="flex min-h-screen">
          <Sidebar />
          <main className="flex-1 min-w-0 overflow-x-hidden">{children}</main>
        </div>
      </body>
    </html>
  );
}
