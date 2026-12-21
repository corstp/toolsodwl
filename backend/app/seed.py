"""Rich initial seed data for WhatYouCan (Policies, Clause Chunks, Whitelist Apps, Versions, Mappings, Requests)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from .cv_seed import CV_APPLICATIONS, CV_POLICY
from .models import (
    Application,
    AppPolicyMapping,
    AppVersion,
    AuditLog,
    Policy,
    PolicyChunk,
    WhitelistRequest,
)
from .services.chunker import chunk_policy_document
from .services.risk_analyzer import analyze_whitelist_request


SEED_POLICIES = [
    {
        "code": "IT-SEC-01",
        "title": "Chính sách Quản lý Danh mục Phần mềm Whitelist & Kiểm soát Cài đặt",
        "category": "security",
        "label_type": "prohibited",
        "version": "2.1",
        "status": "active",
        "effective_date": "2026-01-15",
        "summary": "Quy định nguyên tắc phân loại phần mềm (Approved, Conditional, Restricted, Blocked) và quy trình phê duyệt cài đặt trên thiết bị công ty.",
        "scope_departments": ["All"],
        "content_md": """# Chương 1: Nguyên tắc chung về Whitelist

## Điều 1.1: Phạm vi áp dụng
Chính sách này áp dụng cho toàn bộ máy tính xách tay, máy trạm (Windows, macOS, Linux) và thiết bị làm việc do công ty cấp phát hoặc kết nối vào mạng nội bộ.

## Điều 1.2: Phân loại trạng thái phần mềm
Mọi phần mềm trong hệ thống WhatYouCan được phân thành 4 trạng thái bắt buộc:
- **Approved (Được phép)**: Nhân viên có thể tự cài qua Software Center / Intune hoặc đề nghị IT Ops cài đặt.
- **Conditional (Có điều kiện)**: Chỉ được phép sử dụng khi đã áp dụng đầy đủ cấu hình bảo mật đi kèm (ví dụ: tắt Cloud Sync, cấu hình Proxy, bản quyền hợp lệ).
- **Restricted (Hạn chế theo phòng ban)**: Chỉ cấp cho các nhóm nghiệp vụ đặc thù (Engineering, DevOps, Data, Finance) có phê duyệt của Trưởng bộ phận.
- **Blocked (Bị cấm)**: Nghiêm cấm cài đặt và sử dụng dưới mọi hình thức do rủi ro an ninh, lỗ hổng bảo mật hoặc vi phạm bản quyền.

# Chương 2: Quy trình đề xuất và xử lý vi phạm

## Điều 2.1: Cấm tự ý cài đặt phần mềm ngoài danh mục Whitelist
Nhân viên không được tải và cài đặt tệp thực thi (.exe, .msi, .dmg, .pkg, .deb) từ Internet khi phần mềm chưa nằm trong danh mục Whitelist. Trường hợp có nhu cầu công việc, nhân viên phải gửi Yêu cầu phê duyệt (Whitelist Request) kèm lý do nghiệp vụ để đội An ninh Thông tin thẩm định trong vòng 2 ngày làm việc.

## Điều 2.2: Gỡ bỏ phần mềm bị cấm và chuyển đổi thay thế
Khi phát hiện phần mềm thuộc nhóm Blocked (như WinRAR không bản quyền, AnyDesk, TeamViewer cá nhân, phần mềm crack/torrent), hệ thống EDR/MDM sẽ cảnh báo và yêu cầu gỡ bỏ trong vòng 24 giờ, đồng thời hướng dẫn chuyển sang ứng dụng thay thế hợp lệ trong Whitelist.
""",
    },
    {
        "code": "IT-OPS-02",
        "title": "Quy chuẩn Triển khai, Cài đặt & Kiểm tra Tính toàn vẹn Gói phần mềm (Deployment SOP)",
        "category": "installation",
        "label_type": "caution",
        "version": "1.4",
        "status": "active",
        "effective_date": "2026-02-01",
        "summary": "Hướng dẫn kỹ thuật bắt buộc cho IT Ops khi đóng gói, xác thực chữ ký số, SHA-256 và triển khai phần mềm qua Intune/GPO/Jamf.",
        "scope_departments": ["All"],
        "content_md": """# Chương 1: Kiểm tra tính toàn vẹn trước triển khai

## Điều 1.1: Xác thực nguồn tải và Chữ ký số (Code Signing)
Mọi bộ cài đặt trước khi đưa lên kho triển khai tập trung (Microsoft Intune, Jamf Pro, GPO) phải được tải trực tiếp từ trang chủ chính thức của nhà phát hành hoặc kho gói doanh nghiệp. Kỹ thuật viên bắt buộc kiểm tra chữ ký số hợp lệ (Authenticode / Apple Notarization) và đối chiếu mã băm SHA-256 lưu trên hệ thống WhatYouCan.

## Điều 1.2: Quyền Administrator khi cài đặt
Không cấp quyền Local Administrator vĩnh viễn cho nhân viên chỉ để cài phần mềm. Các ứng dụng yêu cầu quyền hệ thống (như Docker Desktop, WSL2, trình điều khiển mạng, DBeaver driver) bắt buộc triển khai thông qua gói Intune Win32, GPO hoặc phiên hỗ trợ có ghi log của IT Ops.

# Chương 2: Cấu hình hậu cài đặt và kiểm thử

## Điều 2.1: Áp dụng chính sách AppLocker / WDAC và cấu hình bảo mật
Sau khi triển khai, IT Ops phải kiểm tra tệp cấu hình bảo mật bắt buộc của từng phần mềm: bật tự động cập nhật bảo mật (hoặc đồng bộ kênh patch nội bộ), tắt thu thập dữ liệu đo từ xa (telemetry), và áp dụng quy tắc AppLocker/WDAC ở chế độ Audit trước khi chuyển sang Enforce.

## Điều 2.2: Kiểm tra bàn giao thiết bị
Trước khi đóng ticket triển khai, kỹ thuật viên phải hoàn thành Checklist cài đặt trên hệ thống và xác nhận ứng dụng hoạt động ổn định trong môi trường Proxy/Firewall doanh nghiệp.
""",
    },
    {
        "code": "IT-SEC-04",
        "title": "Nội quy Bảo mật Công cụ Phát triển, API Client & Đồng bộ Cloud",
        "category": "developer",
        "label_type": "warning",
        "version": "3.0",
        "status": "active",
        "effective_date": "2026-03-01",
        "summary": "Quy định chặt chẽ đối với công cụ lập trình, Docker, Postman, công cụ ghi chú và kiểm soát chống rò rỉ dữ liệu qua Cloud Sync.",
        "scope_departments": ["Engineering", "DevOps", "QA", "Data", "All"],
        "content_md": """# Chương 1: Kiểm soát dữ liệu trên API Client và Công cụ Ghi chú

## Điều 1.1: Quy định sử dụng Postman và công cụ kiểm thử API
Do cơ chế đồng bộ đám mây mặc định của Postman tiềm ẩn nguy cơ lộ lọt API Key, Bearer Token và cấu trúc hệ thống nội bộ:
- Ưu tiên sử dụng **Bruno** (đã được duyệt Approved, lưu collection cục bộ trên Git nội bộ, không đồng bộ cloud ngoài).
- Nếu bắt buộc sử dụng **Postman** (trạng thái Conditional), nhân viên PHẢI chạy ở chế độ **Lightweight API Client**, không đăng nhập tài khoản cá nhân, cấm tạo Public Workspace và tuyệt đối không lưu mật khẩu/token môi trường Production trong Postman Cloud.

## Điều 1.2: Quy định về công cụ ghi chú (Obsidian, Notion)
Nhân viên sử dụng **Obsidian** chỉ được lưu Vault trên ổ đĩa mã hóa BitLocker/FileVault nội bộ hoặc đồng bộ qua Git/OneDrive doanh nghiệp; nghiêm cấm bật Obsidian Sync cá nhân hoặc cài đặt Community Plugin chưa qua rà soát. Các công cụ lưu ghi chú công cộng không thuộc tenant công ty (như Notion cá nhân) không được phép lưu tài liệu thiết kế, mật khẩu hay dữ liệu khách hàng.

# Chương 2: Quy định triển khai Docker Desktop và Công cụ CSDL

## Điều 2.1: Điều kiện triển khai Docker Desktop
Docker Desktop chỉ cấp cho phòng Engineering và DevOps (trạng thái Conditional):
- Phải sử dụng tài khoản bản quyền Docker Business của công ty (xem thêm IT-LIC-03).
- Trên Windows 11 bắt buộc dùng backend **WSL2**, không bật tùy chọn "Expose daemon on tcp://localhost:2375 without TLS".
- Tắt gửi dữ liệu sử dụng (Usage Statistics/Telemetry) và chỉ pull image từ Registry nội bộ hoặc Official Verified Images.

## Điều 2.2: Truy cập cơ sở dữ liệu bằng DBeaver
DBeaver Community thuộc nhóm Restricted (chỉ dành cho Engineering/Data). Khi kết nối cơ sở dữ liệu Staging/Production phải đi qua SSH Bastion/VPN công ty, bật chế độ Read-Only mặc định và không lưu mật khẩu dạng plain-text.
""",
    },
    {
        "code": "IT-LIC-03",
        "title": "Quy định Bản quyền Phần mềm, Mã nguồn mở & Quản lý Mật khẩu",
        "category": "license",
        "label_type": "recommended",
        "version": "1.2",
        "status": "active",
        "effective_date": "2026-01-20",
        "summary": "Quy định tuân thủ bản quyền thương mại, kiểm soát giấy phép phần mềm miễn phí cho cá nhân nhưng thu phí doanh nghiệp, và chuẩn quản lý mật khẩu.",
        "scope_departments": ["All"],
        "content_md": """# Chương 1: Bản quyền phần mềm thương mại và mã nguồn mở

## Điều 1.1: Cấm sử dụng phần mềm bẻ khóa và vi phạm điều khoản doanh nghiệp
Nghiêm cấm tuyệt đối việc cài đặt phần mềm bẻ khóa (crack/keygen) hoặc sử dụng giấy phép miễn phí chỉ dành cho mục đích cá nhân (Personal Use Only) trên thiết bị công ty. Cụ thể:
- **WinRAR** bị đưa vào danh sách Blocked do rủi ro bản quyền thương mại sau thời hạn dùng thử và lịch sử lỗ hổng thực thi mã từ xa; toàn bộ máy Windows bắt buộc chuyển sang **7-Zip** (mã nguồn mở LGPL).
- **Docker Desktop** yêu cầu cấp phát ghế bản quyền Docker Business theo số lượng nhân sự doanh nghiệp trước khi kích hoạt.

## Điều 1.2: Công cụ AI tạo sinh và tiện ích mở rộng
Các IDE hỗ trợ AI hoặc trợ lý code (như Cursor, GitHub Copilot cá nhân) chỉ được triển khai sau khi ký phụ lục bảo mật Zero Data Retention cấp doanh nghiệp và được Security Officer phê duyệt qua Whitelist Request.

# Chương 2: Quản lý mật khẩu tập trung

## Điều 2.1: Bắt buộc sử dụng trình quản lý mật khẩu chuẩn hóa
Toàn bộ nhân viên phải sử dụng **Bitwarden Enterprise** (Approved) để lưu trữ thông tin đăng nhập công việc. Không lưu mật khẩu hệ thống nội bộ trên trình duyệt cá nhân hoặc tệp văn bản thuần. Bắt buộc kích hoạt xác thực đa yếu tố (MFA/2FA) và SSO công ty ngay khi cài đặt.
""",
    },
]


SEED_APPLICATIONS = [
    {
        "name": "Visual Studio Code",
        "slug": "visual-studio-code",
        "vendor": "Microsoft Corporation",
        "category": "IDE & Code Editor",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Free / MIT",
        "description": "Trình soạn thảo mã nguồn chuẩn cho đội ngũ phát triển phần mềm, hỗ trợ đa nền tảng và tích hợp Git.",
        "usage_notes": "Chỉ cài đặt extension từ nhà phát hành đã xác minh (Verified Publisher). Không đăng nhập Settings Sync bằng tài khoản GitHub cá nhân nếu chứa snippet nội bộ.",
        "allowed_departments": ["All"],
        "tags": ["ide", "code", "editor", "vscode", "lap trinh", "developer", "git"],
        "alternative_app_slugs": [],
        "homepage_url": "https://code.visualstudio.com",
        "versions": [
            {
                "version_constraint": ">= 1.95.0",
                "os_platform": "windows",
                "sha256_hash": "8f434346648f6b96df89dda901c5176b10a6d83961dd3c1ac88b59b2dc327aa4",
                "publisher_signature": "CN=Microsoft Corporation, O=Microsoft Corporation, L=Redmond, S=Washington, C=US",
                "deploy_method": "intune",
                "install_command": "winget install --id Microsoft.VisualStudioCode --exact --silent --scope user",
                "install_checklist": [
                    "Cài đặt bản User Installer qua Software Center / Winget (không cần quyền Local Admin).",
                    "Xác minh chữ ký số Microsoft Corporation trước khi khởi chạy.",
                    "Cấu hình Git user.email bằng email công ty.",
                ],
                "security_configs": [
                    "Đặt telemetry.telemetryLevel = off trong settings.json.",
                    "Bật Workspace Trust (security.workspace.trust.enabled = true).",
                    "Chỉ cài extension từ Verified Publisher.",
                ],
            },
            {
                "version_constraint": ">= 1.95.0",
                "os_platform": "macos",
                "sha256_hash": "3c59dc048e8850243be8079a5c74d07910a6d83961dd3c1ac88b59b2dc327bb1",
                "publisher_signature": "Developer ID Application: Microsoft Corporation (UBF8T346G9)",
                "deploy_method": "jamf",
                "install_command": "brew install --cask visual-studio-code",
                "install_checklist": [
                    "Triển khai qua Jamf Self Service hoặc Homebrew Cask đã duyệt.",
                    "Xác minh Apple Notarization hợp lệ.",
                ],
                "security_configs": [
                    "Tắt Telemetry và bật Workspace Trust.",
                ],
            },
        ],
        "policy_links": [
            ("IT-OPS-02", "Điều 1.1", "Kiểm tra chữ ký số Microsoft và SHA-256 trước khi đóng gói Intune/Jamf."),
        ],
    },
    {
        "name": "7-Zip",
        "slug": "7-zip",
        "vendor": "Igor Pavlov",
        "category": "File Archiver & Utilities",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (LGPL)",
        "description": "Công cụ nén và giải nén tệp tin mã nguồn mở (ZIP, 7Z, TAR, RAR), thay thế chính thức cho WinRAR trên toàn hệ thống Windows.",
        "usage_notes": "Luôn duy trì phiên bản >= 24.08 để vá các lỗ hổng xử lý tệp nén. Khuyến nghị dùng định dạng 7z/AES-256 khi mã hóa tệp gửi nội bộ.",
        "allowed_departments": ["All"],
        "tags": ["nen", "giai nen", "zip", "rar", "7z", "archive", "thay the winrar", "utilities"],
        "alternative_app_slugs": [],
        "homepage_url": "https://www.7-zip.org",
        "versions": [
            {
                "version_constraint": ">= 24.08",
                "os_platform": "windows",
                "sha256_hash": "a1b2c3d4e5f60718293a4b5c6d7e8f90123456789abcdef0123456789abcdef0",
                "publisher_signature": "CN=7-Zip Official MSI (Internal Repackaged Signed)",
                "deploy_method": "gpo",
                "install_command": "winget install --id 7zip.7zip --exact --silent",
                "install_checklist": [
                    "Gỡ bỏ WinRAR nếu đang tồn tại trên máy trạm.",
                    "Triển khai gói MSI 64-bit qua GPO hoặc Intune.",
                    "Kiểm tra phiên bản tối thiểu >= 24.08 sau cài đặt.",
                ],
                "security_configs": [
                    "Bật Mark-of-the-Web (PropagateZoneId) để Windows Defender quét tệp giải nén từ Internet.",
                ],
            }
        ],
        "policy_links": [
            ("IT-LIC-03", "Điều 1.1", "7-Zip là phần mềm thay thế bắt buộc cho WinRAR trên toàn bộ thiết bị Windows."),
        ],
    },
    {
        "name": "Bitwarden",
        "slug": "bitwarden",
        "vendor": "Bitwarden Inc.",
        "category": "Security & Password Manager",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Enterprise Licensed",
        "description": "Trình quản lý mật khẩu doanh nghiệp mã hóa đầu cuối (Zero-Knowledge), hỗ trợ SSO và chia sẻ thông tin đăng nhập an toàn theo nhóm.",
        "usage_notes": "Bắt buộc đăng nhập bằng SSO công ty và bật 2FA. Cấu hình tự động khóa Vault sau 15 phút không hoạt động.",
        "allowed_departments": ["All"],
        "tags": ["password", "mat khau", "vault", "security", "2fa", "mfa", "bao mat"],
        "alternative_app_slugs": [],
        "homepage_url": "https://bitwarden.com",
        "versions": [
            {
                "version_constraint": ">= 2025.10.0",
                "os_platform": "windows",
                "sha256_hash": "b7e23ec29af22b0b4e41da31e868d57226121c84a87d9f8832c4d8d1b4e11902",
                "publisher_signature": "CN=Bitwarden Inc., O=Bitwarden Inc., C=US",
                "deploy_method": "intune",
                "install_command": "winget install --id Bitwarden.Bitwarden --exact --silent",
                "install_checklist": [
                    "Cài đặt Bitwarden Desktop và Extension trình duyệt Chrome/Edge từ kho chính thức.",
                    "Đăng nhập thông qua Enterprise SSO (Login with SSO).",
                    "Kích hoạt xác thực 2 bước (Authenticator App / Hardware Key).",
                ],
                "security_configs": [
                    "Thiết lập Vault Timeout = 15 phút, hành động = Lock.",
                    "Tắt tính năng lưu mật khẩu mặc định của trình duyệt web.",
                ],
            },
            {
                "version_constraint": ">= 2025.10.0",
                "os_platform": "macos",
                "sha256_hash": "c9f14ad29af22b0b4e41da31e868d57226121c84a87d9f8832c4d8d1b4e11944",
                "publisher_signature": "Developer ID Application: 8bit Solutions LLC",
                "deploy_method": "jamf",
                "install_command": "brew install --cask bitwarden",
                "install_checklist": [
                    "Cài đặt qua Jamf Self Service.",
                    "Kích hoạt Touch ID kết hợp Vault Timeout 15 phút.",
                ],
                "security_configs": [
                    "Bắt buộc SSO công ty và MFA.",
                ],
            },
        ],
        "policy_links": [
            ("IT-LIC-03", "Điều 2.1", "Bắt buộc sử dụng Bitwarden Enterprise kèm MFA và SSO cho toàn bộ tài khoản công việc."),
        ],
    },
    {
        "name": "Docker Desktop",
        "slug": "docker-desktop",
        "vendor": "Docker Inc.",
        "category": "Containers & DevOps",
        "status": "conditional",
        "risk_level": "medium",
        "license_type": "Commercial (Docker Business)",
        "description": "Nền tảng chạy container cục bộ cho môi trường phát triển microservices, Kubernetes và kiểm thử tích hợp.",
        "usage_notes": "Chỉ cấp cho phòng Engineering & DevOps sau khi được phân bổ ghế bản quyền Docker Business. Bắt buộc dùng WSL2 và tắt mở cổng TCP 2375 không mã hóa.",
        "allowed_departments": ["Engineering", "DevOps"],
        "tags": ["docker", "container", "wsl2", "devops", "kubernetes", "k8s", "microservices"],
        "alternative_app_slugs": [],
        "homepage_url": "https://www.docker.com/products/docker-desktop",
        "versions": [
            {
                "version_constraint": ">= 4.35.0",
                "os_platform": "windows",
                "sha256_hash": "d4735e3a265e16eee03f59718b9b5d03019c07d8b6c51f90da3a666eec13ab35",
                "publisher_signature": "CN=Docker Inc, O=Docker Inc, L=Palo Alto, S=California, C=US",
                "deploy_method": "intune",
                "install_command": "DockerDesktopInstaller.exe install --quiet --accept-license --backend=wsl-2",
                "install_checklist": [
                    "Xác nhận người dùng thuộc phòng Engineering/DevOps và đã được cấp ghế Docker Business.",
                    "IT Ops bật sẵn tính năng Windows Subsystem for Linux 2 (WSL2) và Virtual Machine Platform.",
                    "Triển khai gói cài đặt qua Intune kèm tệp cấu hình admin-settings.json đã khóa chính sách.",
                    "Thêm tài khoản người dùng vào nhóm docker-users (không cấp Local Admin toàn quyền).",
                ],
                "security_configs": [
                    "KHÔNG bật 'Expose daemon on tcp://localhost:2375 without TLS'.",
                    "Tắt Send usage statistics (Telemetry = false).",
                    "Cấu hình Registry Mirror trỏ về Private Registry nội bộ của công ty.",
                    "Bật Enhanced Container Isolation (ECI) trong Docker Business.",
                ],
            },
            {
                "version_constraint": ">= 4.35.0",
                "os_platform": "macos",
                "sha256_hash": "e5846f4b376f27fff14f60829c0c6e14120d18e9c7d62f01eb4b777ffd24bc46",
                "publisher_signature": "Developer ID Application: Docker Inc (9BNSXJN65R)",
                "deploy_method": "jamf",
                "install_command": "sudo /Volumes/Docker/Docker.app/Contents/MacOS/install --accept-license",
                "install_checklist": [
                    "Cấp bản quyền Docker Business trên cổng quản trị.",
                    "Triển khai qua Jamf kèm cấu hình khóa registry nội bộ.",
                ],
                "security_configs": [
                    "Bật Apple Virtualization framework + VirtioFS.",
                    "Tắt Telemetry và kích hoạt Enhanced Container Isolation.",
                ],
            },
        ],
        "policy_links": [
            ("IT-SEC-04", "Điều 2.1", "Bắt buộc dùng WSL2, tắt cổng TCP 2375 không TLS, tắt telemetry và chỉ pull image từ nguồn duyệt."),
            ("IT-LIC-03", "Điều 1.1", "Yêu cầu phân bổ bản quyền Docker Business trước khi kích hoạt trên máy doanh nghiệp."),
            ("IT-OPS-02", "Điều 1.2", "Triển khai qua Intune/IT Ops, không cấp quyền Local Admin lâu dài cho lập trình viên."),
        ],
    },
    {
        "name": "Bruno",
        "slug": "bruno",
        "vendor": "Bruno Open Source",
        "category": "API Testing & Development",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (MIT)",
        "description": "Công cụ kiểm thử REST/GraphQL API hoạt động hoàn toàn offline, lưu collection dưới dạng tệp thuần trong Git nội bộ, không đồng bộ đám mây bên thứ ba.",
        "usage_notes": "Phần mềm được khuyến nghị ưu tiên thay thế Postman để ngăn ngừa rò rỉ API Key/Token ra Cloud bên ngoài.",
        "allowed_departments": ["Engineering", "QA", "DevOps"],
        "tags": ["api", "rest", "graphql", "http", "postman alternative", "offline", "testing", "bruno"],
        "alternative_app_slugs": [],
        "homepage_url": "https://www.usebruno.com",
        "versions": [
            {
                "version_constraint": ">= 1.34.0",
                "os_platform": "windows",
                "sha256_hash": "f0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcde",
                "publisher_signature": "CN=Bruno Software",
                "deploy_method": "winget",
                "install_command": "winget install --id Bruno.Bruno --exact --silent",
                "install_checklist": [
                    "Cài đặt qua Software Center hoặc Winget.",
                    "Lưu thư mục collection trong repository Git nội bộ, thêm tệp chứa secret vào .gitignore.",
                ],
                "security_configs": [
                    "Không commit mật khẩu/token thật vào tệp .bru — sử dụng biến môi trường Secret cục bộ.",
                ],
            }
        ],
        "policy_links": [
            ("IT-SEC-04", "Điều 1.1", "Là công cụ kiểm thử API ưu tiên (Approved) thay thế Postman nhờ cơ chế offline-first."),
        ],
    },
    {
        "name": "Postman",
        "slug": "postman",
        "vendor": "Postman Inc.",
        "category": "API Testing & Development",
        "status": "conditional",
        "risk_level": "medium",
        "license_type": "Freemium / Enterprise",
        "description": "Công cụ kiểm thử và tài liệu hóa API phổ biến. Có cơ chế đồng bộ đám mây nên chịu sự kiểm soát bảo mật chặt chẽ.",
        "usage_notes": "Bắt buộc chạy chế độ Lightweight API Client (không đăng nhập Cloud) hoặc dùng tài khoản Enterprise được cấp. Khuyến nghị chuyển sang Bruno.",
        "allowed_departments": ["Engineering", "QA"],
        "tags": ["api", "postman", "rest", "graphql", "http client", "cloud sync", "testing"],
        "alternative_app_slugs": ["bruno"],
        "homepage_url": "https://www.postman.com",
        "versions": [
            {
                "version_constraint": ">= 11.18.0",
                "os_platform": "windows",
                "sha256_hash": "99887766554433221100ffeeddccbbaa99887766554433221100ffeeddccbbaa",
                "publisher_signature": "CN=Postman, Inc., O=Postman, Inc., C=US",
                "deploy_method": "self_service",
                "install_command": "winget install --id Postman.Postman --exact --silent",
                "install_checklist": [
                    "Đánh giá xem có thể dùng Bruno thay thế trước khi cài Postman.",
                    "Cài đặt phiên bản mới nhất từ Software Center.",
                    "Chọn 'Use Lightweight API Client' ngay màn hình khởi động đầu tiên.",
                ],
                "security_configs": [
                    "KHÔNG đăng nhập bằng tài khoản cá nhân để tránh tự động đồng bộ lên Postman Cloud.",
                    "Cấm tuyệt đối tạo Public Workspace hoặc lưu token Production trong Environment.",
                ],
            }
        ],
        "policy_links": [
            ("IT-SEC-04", "Điều 1.1", "Bắt buộc dùng chế độ Lightweight API Client, cấm đồng bộ Cloud cá nhân và cấm lưu token Production."),
        ],
    },
    {
        "name": "Obsidian",
        "slug": "obsidian",
        "vendor": "Dynalist Inc.",
        "category": "Knowledge & Note Taking",
        "status": "conditional",
        "risk_level": "medium",
        "license_type": "Commercial License Required for Work",
        "description": "Ứng dụng ghi chú Markdown lưu trữ cục bộ (Local-first), phù hợp tài liệu kỹ thuật và quản trị tri thức cá nhân.",
        "usage_notes": "Yêu cầu giấy phép Commercial của công ty. Chỉ lưu Vault trên máy đã mã hóa BitLocker/FileVault; cấm bật Obsidian Sync cá nhân và cấm cài Community Plugin chưa duyệt.",
        "allowed_departments": ["All"],
        "tags": ["note", "ghi chu", "markdown", "knowledge", "wiki", "obsidian", "offline"],
        "alternative_app_slugs": [],
        "homepage_url": "https://obsidian.md",
        "versions": [
            {
                "version_constraint": ">= 1.7.4",
                "os_platform": "windows",
                "sha256_hash": "11223344556677889900aabbccddeeff11223344556677889900aabbccddeeff",
                "publisher_signature": "CN=Dynalist Inc.",
                "deploy_method": "self_service",
                "install_command": "winget install --id Obsidian.Obsidian --exact --silent",
                "install_checklist": [
                    "Đăng ký giấy phép Commercial License với bộ phận IT Asset.",
                    "Khởi tạo Vault trong thư mục nội bộ đã mã hóa đĩa.",
                ],
                "security_configs": [
                    "Giữ bật Restricted Mode (chặn Community Plugins chưa thẩm định).",
                    "Không sử dụng dịch vụ Obsidian Sync cá nhân.",
                ],
            }
        ],
        "policy_links": [
            ("IT-SEC-04", "Điều 1.2", "Chỉ lưu Vault cục bộ hoặc OneDrive doanh nghiệp; cấm bật Cloud Sync cá nhân và plugin chưa duyệt."),
        ],
    },
    {
        "name": "DBeaver Community",
        "slug": "dbeaver-community",
        "vendor": "DBeaver Corp",
        "category": "Database Management",
        "status": "restricted",
        "risk_level": "medium",
        "license_type": "Open Source (Apache 2.0)",
        "description": "Công cụ quản trị cơ sở dữ liệu đa hệ (PostgreSQL, MySQL, Oracle, SQL Server) dành riêng cho kỹ sư phần mềm và dữ liệu.",
        "usage_notes": "Chỉ cấp cho Engineering & Data. Bắt buộc kết nối CSDL qua SSH Bastion/VPN nội bộ, bật chế độ Read-Only cho môi trường Production.",
        "allowed_departments": ["Engineering", "Data", "DevOps"],
        "tags": ["database", "sql", "csdl", "postgres", "mysql", "dbeaver", "data"],
        "alternative_app_slugs": [],
        "homepage_url": "https://dbeaver.io",
        "versions": [
            {
                "version_constraint": ">= 24.2.0",
                "os_platform": "windows",
                "sha256_hash": "55667788990011223344aabbccddeeff55667788990011223344aabbccddeeff",
                "publisher_signature": "CN=DBeaver Corporation",
                "deploy_method": "intune",
                "install_command": "winget install --id dbeaver.dbeaver --exact --silent",
                "install_checklist": [
                    "Cần phê duyệt của Trưởng phòng Engineering/Data.",
                    "Cài đặt qua Intune/Software Center kèm JDBC Driver từ nguồn nội bộ.",
                    "Cấu hình SSH Tunnel kết nối qua Bastion Host.",
                ],
                "security_configs": [
                    "Bật Connection Type = Production (Read-Only, yêu cầu xác nhận trước khi thực thi truy vấn ghi).",
                    "Không lưu mật khẩu CSDL trong cấu hình cục bộ (tắt Save password locally).",
                ],
            }
        ],
        "policy_links": [
            ("IT-SEC-04", "Điều 2.2", "Kết nối CSDL qua Bastion/VPN, bật Read-Only mặc định cho Production và không lưu mật khẩu cục bộ."),
        ],
    },
    {
        "name": "WinRAR",
        "slug": "winrar",
        "vendor": "win.rar GmbH",
        "category": "File Archiver & Utilities",
        "status": "blocked",
        "risk_level": "high",
        "license_type": "Trialware / Paid Commercial",
        "description": "Phần mềm nén và giải nén tệp RAR thương mại. Bị cấm cài đặt do không có giấy phép doanh nghiệp và nhiều lỗ hổng thực thi mã nghiêm trọng trong các bản cũ.",
        "usage_notes": "BỊ CẤM (Blocked). Toàn bộ nhân viên sử dụng 7-Zip thay thế.",
        "allowed_departments": [],
        "tags": ["rar", "zip", "nen", "giai nen", "winrar", "blocked", "cam"],
        "alternative_app_slugs": ["7-zip"],
        "homepage_url": "https://www.win-rar.com",
        "versions": [
            {
                "version_constraint": "ALL VERSIONS BLOCKED",
                "os_platform": "windows",
                "sha256_hash": "",
                "publisher_signature": "CN=win.rar GmbH",
                "deploy_method": "gpo",
                "install_command": "",
                "install_checklist": [
                    "Gỡ cài đặt WinRAR khỏi thiết bị Windows ngay lập tức.",
                    "Cài đặt 7-Zip (>= 24.08) để thay thế.",
                ],
                "security_configs": [
                    "Chặn tệp thực thi WinRAR.exe và Rar.exe qua Windows AppLocker.",
                ],
            }
        ],
        "policy_links": [
            ("IT-LIC-03", "Điều 1.1", "WinRAR bị cấm do rủi ro bản quyền thương mại và lỗ hổng bảo mật; bắt buộc dùng 7-Zip."),
            ("IT-SEC-01", "Điều 2.2", "Gỡ bỏ trong vòng 24 giờ nếu phát hiện trên thiết bị công ty."),
        ],
    },
    {
        "name": "AnyDesk",
        "slug": "anydesk",
        "vendor": "AnyDesk Software GmbH",
        "category": "Remote Access",
        "status": "blocked",
        "risk_level": "critical",
        "license_type": "Commercial / Unauthorized Remote Control",
        "description": "Công cụ điều khiển máy tính từ xa vượt qua tường lửa doanh nghiệp, thường bị lợi dụng trong các cuộc tấn công social engineering và xâm nhập mạng.",
        "usage_notes": "BỊ CẤM TUYỆT ĐỐI (Blocked). Khi cần hỗ trợ từ xa, sử dụng Microsoft Teams Screen Share hoặc công cụ hỗ trợ chính thức của IT Helpdesk qua VPN nội bộ.",
        "allowed_departments": [],
        "tags": ["remote", "dieu khien tu xa", "anydesk", "teamviewer", "blocked", "cam", "security risk"],
        "alternative_app_slugs": [],
        "homepage_url": "https://anydesk.com",
        "versions": [
            {
                "version_constraint": "ALL VERSIONS BLOCKED",
                "os_platform": "windows",
                "sha256_hash": "",
                "publisher_signature": "CN=AnyDesk Software GmbH",
                "deploy_method": "gpo",
                "install_command": "",
                "install_checklist": [
                    "Chặn AnyDesk.exe tại AppLocker/EDR và chặn tên miền *.anydesk.com trên Firewall.",
                ],
                "security_configs": [
                    "Cảnh báo SOC ngay lập tức nếu phát hiện tiến trình AnyDesk chạy trên thiết bị đầu cuối.",
                ],
            }
        ],
        "policy_links": [
            ("IT-SEC-01", "Điều 2.2", "Phần mềm điều khiển từ xa ngoài luồng bị cấm tuyệt đối và phải gỡ bỏ ngay."),
        ],
    },
]

SEED_POLICIES.append(CV_POLICY)
SEED_APPLICATIONS.extend(CV_APPLICATIONS)


def sync_seed_catalog(db: Session) -> dict[str, int]:
    """Idempotently ensure all built-in policies and applications (including Computer Vision tools) exist."""
    added_policies = 0
    added_apps = 0

    policy_by_code: dict[str, Policy] = {p.code: p for p in db.query(Policy).all()}
    for p_data in SEED_POLICIES:
        if p_data["code"] in policy_by_code:
            continue
        policy = Policy(
            code=p_data["code"],
            title=p_data["title"],
            category=p_data["category"],
            label_type=p_data.get("label_type", "caution"),
            version=p_data["version"],
            status=p_data["status"],
            effective_date=p_data["effective_date"],
            summary=p_data["summary"],
            content_md=p_data["content_md"],
            source_filename=f"{p_data['code']}-v{p_data['version']}.md",
            scope_departments=p_data["scope_departments"],
        )
        db.add(policy)
        db.flush()

        for ch in chunk_policy_document(p_data["content_md"], default_label=policy.label_type):
            db.add(
                PolicyChunk(
                    policy_id=policy.id,
                    chunk_index=ch.chunk_index,
                    section_ref=ch.section_ref,
                    heading=ch.heading,
                    label_type=ch.label_type,
                    content=ch.content,
                    keywords=ch.keywords,
                )
            )
        policy_by_code[policy.code] = policy
        added_policies += 1

    db.flush()

    existing_slugs = {a.slug for a in db.query(Application.slug).all()}
    for a_data in SEED_APPLICATIONS:
        if a_data["slug"] in existing_slugs:
            continue
        app = Application(
            name=a_data["name"],
            slug=a_data["slug"],
            vendor=a_data["vendor"],
            category=a_data["category"],
            status=a_data["status"],
            risk_level=a_data["risk_level"],
            license_type=a_data["license_type"],
            description=a_data["description"],
            usage_notes=a_data["usage_notes"],
            allowed_departments=a_data["allowed_departments"],
            tags=a_data["tags"],
            alternative_app_slugs=a_data["alternative_app_slugs"],
            homepage_url=a_data["homepage_url"],
        )
        db.add(app)
        db.flush()

        for v_data in a_data["versions"]:
            db.add(
                AppVersion(
                    app_id=app.id,
                    version_constraint=v_data["version_constraint"],
                    os_platform=v_data["os_platform"],
                    sha256_hash=v_data["sha256_hash"],
                    publisher_signature=v_data["publisher_signature"],
                    deploy_method=v_data["deploy_method"],
                    install_command=v_data["install_command"],
                    install_checklist=v_data["install_checklist"],
                    security_configs=v_data["security_configs"],
                )
            )

        for p_code, sec_ref, req_summary in a_data.get("policy_links", []):
            pol = policy_by_code.get(p_code)
            if pol:
                db.add(
                    AppPolicyMapping(
                        app_id=app.id,
                        policy_id=pol.id,
                        section_ref=sec_ref,
                        requirement_summary=req_summary,
                        is_mandatory=True,
                    )
                )
        existing_slugs.add(app.slug)
        added_apps += 1

    if added_policies > 0 or added_apps > 0:
        db.add(
            AuditLog(
                actor="system",
                action="CATALOG_SYNCED",
                entity_type="system",
                entity_id="cv_catalog",
                summary=f"Đồng bộ bổ sung {added_apps} ứng dụng (bao gồm bộ công cụ Computer Vision) và {added_policies} nội quy mới.",
                details={"added_apps": added_apps, "added_policies": added_policies},
            )
        )
        db.commit()

    return {"added_apps": added_apps, "added_policies": added_policies}


def seed_initial_data(db: Session) -> None:
    """Populate database with rich enterprise sample data and sync any newly added built-in catalog items."""
    is_fresh = db.query(Policy).count() == 0 and db.query(Application).count() == 0
    sync_seed_catalog(db)
    if not is_fresh:
        return

    # Seed two realistic pending Whitelist Requests with AI Risk Pre-Screening
    sample_requests = [
        {
            "requester_name": "Nguyễn Minh Quân",
            "requester_email": "quan.nm@company.vn",
            "department": "Engineering",
            "requested_app_name": "Cursor IDE",
            "requested_vendor": "Anysphere Inc.",
            "requested_version": ">= 0.45",
            "os_platform": "windows",
            "category": "IDE & Code Editor",
            "license_type": "Commercial AI Subscription",
            "business_justification": "Hỗ trợ tăng tốc viết unit test và refactor mã nguồn TypeScript/Python cho dự án nội bộ.",
            "cloud_sync_or_network": True,
            "requires_admin_rights": False,
        },
        {
            "requester_name": "Trần Thảo Vy",
            "requester_email": "vy.tt@company.vn",
            "department": "Operations",
            "requested_app_name": "Foxit PDF Reader",
            "requested_vendor": "Foxit Software",
            "requested_version": ">= 2025.1",
            "os_platform": "windows",
            "category": "PDF & Documents",
            "license_type": "Free Enterprise",
            "business_justification": "Đọc, ghi chú và kiểm tra chữ ký số hợp đồng PDF hàng ngày cho phòng Vận hành.",
            "cloud_sync_or_network": False,
            "requires_admin_rights": True,
        },
    ]

    for req_data in sample_requests:
        analysis = analyze_whitelist_request(
            db=db,
            app_name=req_data["requested_app_name"],
            vendor=req_data["requested_vendor"],
            category=req_data["category"],
            license_type=req_data["license_type"],
            os_platform=req_data["os_platform"],
            department=req_data["department"],
            justification=req_data["business_justification"],
            cloud_sync_or_network=req_data["cloud_sync_or_network"],
            requires_admin_rights=req_data["requires_admin_rights"],
        )
        db.add(WhitelistRequest(**req_data, status="pending", ai_risk_analysis=analysis))

    db.add(
        AuditLog(
            actor="system",
            action="SEED_INITIALIZED",
            entity_type="system",
            entity_id="init",
            summary="Khởi tạo dữ liệu mẫu: 10 ứng dụng Whitelist, 4 bộ nội quy doanh nghiệp và 2 yêu cầu chờ duyệt.",
            details={"apps": len(SEED_APPLICATIONS), "policies": len(SEED_POLICIES)},
        )
    )
    db.commit()
