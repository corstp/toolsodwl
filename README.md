# WhatYouCan — Quản lý Ứng dụng Whitelist & Trợ lý AI Nội quy

Nền tảng quản trị danh mục phần mềm được phép cài đặt (**Application Whitelist**) tích hợp **AI phân tích tìm kiếm ngữ nghĩa**, **đánh giá rủi ro phê duyệt**, và **hỏi đáp trực tiếp về nội quy triển khai/cài đặt** kèm trích dẫn chính xác điều khoản văn bản.

## Tính năng chính

1. **Quản lý Danh mục Whitelist (`/catalog`)**
   - Quản lý trạng thái phê duyệt (`Approved`, `Conditional`, `Restricted`, `Blocked`), phiên bản hợp lệ theo HĐH (`Windows`, `macOS`, `Linux`), chữ ký số, mã SHA-256 và nội quy bảo mật áp dụng.
   - **Xuất cấu hình triển khai IT Ops**: Markdown Checklist, Windows AppLocker XML (Draft), Microsoft Intune Template JSON (Draft), PowerShell Compliance Check Script.
2. **Trợ lý AI Nội quy & Triển khai (`/copilot`)**
   - Kiến trúc **Hybrid Agentic RAG**: truy vấn trực tiếp Whitelist DB kết hợp tìm kiếm ngữ nghĩa theo điều khoản nội quy (`Chương / Điều / Khoản`).
   - Giao diện 2 cột: khung chat bên trái + panel **Ứng dụng khớp, Checklist cài đặt tương tác và Trích dẫn nguyên văn nội quy** bên phải.
   - Chạy sẵn ngay lập tức ở chế độ **Grounded Local RAG** (không cần API key, chống ảo giác), hoặc bật **Google Gemini / OpenAI / Ollama (On-premise)** trong mục **Cấu hình AI**.
3. **Nội quy & SOP (`/policies`)**
   - Hỗ trợ soạn Markdown hoặc tải lên tệp `PDF`, `DOCX`, `MD`, `TXT` — tự động bóc tách theo cấu trúc điều khoản.
   - Tính năng **AI Quét ảnh hưởng Whitelist**: cảnh báo các ứng dụng hiện có có thể bị ảnh hưởng bởi nội quy mới.
4. **Yêu cầu Cấp phép & AI Phân tích Rủi ro (`/requests`)**
   - Khi nhân viên gửi yêu cầu cài phần mềm mới, AI tự động chấm điểm rủi ro (`0–100`), phát hiện cảnh báo tuân thủ (Cloud Sync, Local Admin, Bản quyền), đề xuất phần mềm thay thế sẵn có và tự động đồng bộ vào Whitelist khi duyệt.

---

## Cách chạy nhanh tại máy cục bộ (Windows / macOS / Linux)

### 1. Chạy Backend (FastAPI — cổng `8000`)

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

> Khi khởi chạy lần đầu, hệ thống tự động tạo cơ sở dữ liệu SQLite (`backend/data/whatyoucan.db`) và nạp sẵn **10 ứng dụng Whitelist**, **4 bộ nội quy doanh nghiệp** (`IT-SEC-01`, `IT-OPS-02`, `IT-SEC-04`, `IT-LIC-03`) và **2 yêu cầu mẫu chờ duyệt**.
> Tài liệu OpenAPI Swagger: `http://localhost:8000/docs`

### 2. Chạy Frontend (Next.js — cổng `3000`)

```powershell
cd frontend
npm run dev
```

Mở trình duyệt tại: `http://localhost:3000`

### 3. Chạy kiểm thử tự động Backend

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

### 4. Triển khai bằng Docker Compose (Tùy chọn)

```bash
cp .env.example .env
docker compose up --build
```
