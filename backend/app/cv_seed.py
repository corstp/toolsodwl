"""Computer Vision whitelist applications and CV-specific enterprise security policy."""

from __future__ import annotations

CV_POLICY = {
    "code": "IT-CV-05",
    "title": "Nội quy Triển khai Công cụ Computer Vision, GPU/CUDA & Bảo mật Dữ liệu Hình ảnh",
    "category": "developer",
    "label_type": "warning",
    "version": "1.0",
    "status": "active",
    "effective_date": "2026-03-15",
    "summary": "Quy chuẩn cài đặt bộ công cụ Thị giác Máy tính (CUDA, Miniforge, CVAT, Label Studio, ONNX, OpenVINO, Camera SDK) và nguyên tắc bảo vệ dữ liệu ảnh/video nội bộ.",
    "scope_departments": ["Engineering", "AI / Computer Vision", "R&D", "Data", "All"],
    "content_md": """# Chương 1: Bảo mật dữ liệu ảnh, video và bản quyền môi trường Python

## Điều 1.1: Cấm tải dữ liệu hình ảnh nội bộ lên công cụ gán nhãn công cộng
Nghiêm cấm tuyệt đối việc tải lên ảnh dây chuyền sản xuất, ảnh sản phẩm mẫu, ảnh khuôn mặt nhân sự hoặc dữ liệu khách hàng lên các dịch vụ gán nhãn công cộng (như **Roboflow Public Cloud** bản miễn phí). Toàn bộ tác vụ gán nhãn phải thực hiện cục bộ hoặc trên máy chủ nội bộ bằng **CVAT Self-Hosted**, **Label Studio** hoặc **X-AnyLabeling** ở chế độ offline.

## Điều 1.2: Cấm sử dụng Anaconda bản thương mại không giấy phép
Do điều khoản bản quyền doanh nghiệp của Anaconda Inc., cấm cài đặt **Anaconda Distribution** trên máy công ty. Toàn bộ kỹ sư Computer Vision bắt buộc sử dụng **Miniforge (Conda-forge / Mamba)** đã được phê duyệt mã nguồn mở.

# Chương 2: Cảnh báo an toàn mô hình và tương thích GPU

## Điều 2.1: Cảnh báo rủi ro tệp trọng số Pickle (.pt / .pkl) không rõ nguồn gốc
Cảnh báo lỗ hổng thực thi mã từ xa (Pickle Deserialization) khi nạp trọng số mô hình PyTorch tải từ nguồn không xác minh. Khuyến nghị chuyển đổi và kiểm tra mô hình ở định dạng **ONNX** hoặc **SafeTensors**, kiểm tra kiến trúc bằng **Netron** trước khi triển khai suy luận trên **ONNX Runtime**, **TensorRT** hoặc **OpenVINO**.

## Điều 2.2: Cẩn thận đồng bộ phiên bản NVIDIA Driver, CUDA Toolkit và C++ Build Tools
Cần kiểm tra kỹ ma trận tương thích giữa NVIDIA GPU Driver, **CUDA Toolkit**, **TensorRT** và **Visual Studio Build Tools / CMake** trước khi cài đặt để tránh lỗi biên dịch OpenCV CUDA hoặc xung đột driver hệ thống.

# Chương 3: Bộ công cụ khuyến khích cho dự án Computer Vision

## Điều 3.1: Khuyến khích sử dụng chuỗi công cụ chuẩn hóa mã nguồn mở
Khuyến khích các nhóm Computer Vision sử dụng trọn bộ phần mềm đã duyệt trong Whitelist: **Miniforge**, **PyCharm Community / VS Code**, **NVIDIA CUDA Toolkit**, **CVAT**, **Label Studio**, **FiftyOne**, **Netron**, **FFmpeg**, **CloudCompare**, **MeshLab**, **ONNX Runtime**, **Intel OpenVINO** và **MLflow**.

## Điều 3.2: Cẩn thận khi cài đặt SDK Camera công nghiệp
Các bộ SDK giao tiếp phần cứng camera (**Intel RealSense SDK 2.0**, **Basler pylon**) yêu cầu cài driver nhân hệ điều hành và cấu hình firewall GigE Vision — phải được IT Ops thẩm định và triển khai theo quy trình [IT-OPS-02].
""",
}


CV_APPLICATIONS = [
    {
        "name": "NVIDIA CUDA Toolkit",
        "slug": "nvidia-cuda-toolkit",
        "vendor": "NVIDIA Corporation",
        "category": "Computer Vision - GPU & Runtime",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Free (NVIDIA CUDA EULA)",
        "description": "Bộ công cụ tính toán song song trên GPU NVIDIA (nvcc, cuBLAS, cuFFT, Nsight) bắt buộc để huấn luyện và suy luận PyTorch, TensorFlow, OpenCV CUDA.",
        "usage_notes": "Kiểm tra tương thích phiên bản GPU Driver trước khi cài đặt (khuyến nghị CUDA 12.4/12.6). Chỉ tải từ trang chủ developer.nvidia.com.",
        "allowed_departments": ["AI / Computer Vision", "Engineering", "R&D", "Data"],
        "tags": ["computer vision", "cv", "gpu", "cuda", "nvidia", "pytorch", "opencv", "deep learning"],
        "alternative_app_slugs": [],
        "homepage_url": "https://developer.nvidia.com/cuda-toolkit",
        "versions": [
            {
                "version_constraint": ">= 12.4, < 13.0",
                "os_platform": "windows",
                "sha256_hash": "4a1c9e2f8b7d60123456789abcdef0123456789abcdef0123456789abcde1204",
                "publisher_signature": "CN=NVIDIA Corporation, O=NVIDIA Corporation, C=US",
                "deploy_method": "intune",
                "install_command": "winget install --id Nvidia.CUDA --exact --silent",
                "install_checklist": [
                    "Cập nhật NVIDIA Game Ready / Studio / Enterprise Driver mới nhất trước khi cài CUDA.",
                    "Cài đặt Visual Studio Build Tools (MSVC) trước nếu cần biên dịch CUDA C++ extensions.",
                    "Kiểm tra sau cài đặt bằng lệnh `nvcc --version` và `nvidia-smi`.",
                ],
                "security_configs": [
                    "Tắt NVIDIA Telemetry Services không cần thiết trên máy trạm huấn luyện.",
                    "Cố định biến môi trường CUDA_PATH theo phiên bản chuẩn của dự án.",
                ],
            },
            {
                "version_constraint": ">= 12.4, < 13.0",
                "os_platform": "linux",
                "sha256_hash": "5b2d0f3e9c8e7123456789abcdef0123456789abcdef0123456789abcde1205",
                "publisher_signature": "NVIDIA Official APT Repository GPG Key",
                "deploy_method": "manual",
                "install_command": "sudo apt-get install -y cuda-toolkit-12-6",
                "install_checklist": [
                    "Thêm NVIDIA CUDA keyring chính thức và xác thực chữ ký GPG.",
                    "Cấu hình PATH & LD_LIBRARY_PATH trỏ tới /usr/local/cuda.",
                ],
                "security_configs": [
                    "Không chạy tiến trình huấn luyện bằng quyền root; dùng Docker NVIDIA Container Toolkit.",
                ],
            },
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 2.2", "Kiểm tra ma trận tương thích NVIDIA Driver, CUDA Toolkit và C++ Build Tools."),
        ],
    },
    {
        "name": "NVIDIA TensorRT",
        "slug": "nvidia-tensorrt",
        "vendor": "NVIDIA Corporation",
        "category": "Computer Vision - Inference & Edge",
        "status": "conditional",
        "risk_level": "medium",
        "license_type": "Free (NVIDIA TensorRT EULA)",
        "description": "SDK tối ưu hóa và tăng tốc suy luận Deep Learning (FP16/INT8 quantization) cho triển khai Computer Vision thời gian thực trên GPU NVIDIA và Jetson.",
        "usage_notes": "Chỉ triển khai cho mô hình đã chuyển sang định dạng ONNX và qua kiểm tra bảo mật. Không tái phân phối nhị phân TensorRT ra ngoài sản phẩm nếu chưa rà soát EULA.",
        "allowed_departments": ["AI / Computer Vision", "Engineering", "R&D"],
        "tags": ["computer vision", "cv", "tensorrt", "inference", "edge", "gpu", "nvidia", "onnx", "fp16", "int8"],
        "alternative_app_slugs": ["onnx-runtime", "intel-openvino-toolkit"],
        "homepage_url": "https://developer.nvidia.com/tensorrt",
        "versions": [
            {
                "version_constraint": ">= 10.4.0",
                "os_platform": "windows",
                "sha256_hash": "6c3e1a4f0d9f823456789abcdef0123456789abcdef0123456789abcde1040",
                "publisher_signature": "CN=NVIDIA Corporation",
                "deploy_method": "manual",
                "install_command": "pip install tensorrt --extra-index-url https://pypi.nvidia.com",
                "install_checklist": [
                    "Đảm bảo phiên bản CUDA Toolkit và cuDNN khớp chính xác bảng yêu cầu của TensorRT 10.x.",
                    "Chuyển đổi mô hình nguồn sang ONNX trước khi build engine (.engine/.plan) bằng trtexec.",
                ],
                "security_configs": [
                    "Lưu ý tệp .engine gắn với kiến trúc GPU cụ thể — chỉ build trong môi trường CI/CD hoặc máy trạm đã kiểm duyệt.",
                ],
            },
            {
                "version_constraint": ">= 10.4.0",
                "os_platform": "linux",
                "sha256_hash": "7d4f2b501e0a93456789abcdef0123456789abcdef0123456789abcde1041",
                "publisher_signature": "NVIDIA Official APT Repository GPG Key",
                "deploy_method": "manual",
                "install_command": "sudo apt-get install -y tensorrt",
                "install_checklist": [
                    "Xác minh trtexec hoạt động trên GPU mục tiêu.",
                ],
                "security_configs": [
                    "Ưu tiên chạy suy luận trong container nội bộ có giới hạn quyền thiết bị GPU.",
                ],
            },
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 2.1", "Chuyển mô hình sang ONNX và kiểm tra bằng Netron trước khi build TensorRT engine."),
        ],
    },
    {
        "name": "Intel OpenVINO Toolkit",
        "slug": "intel-openvino-toolkit",
        "vendor": "Intel Corporation",
        "category": "Computer Vision - Inference & Edge",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (Apache 2.0)",
        "description": "Bộ công cụ tối ưu hóa và suy luận Computer Vision tốc độ cao trên Intel CPU, iGPU và NPU, lý tưởng cho thiết bị Edge/IPC không có GPU rời.",
        "usage_notes": "Khuyến khích dùng cho bài toán triển khai Edge/IPC nhà máy và laptop Windows không có card NVIDIA.",
        "allowed_departments": ["All"],
        "tags": ["computer vision", "cv", "openvino", "intel", "inference", "edge", "cpu", "npu", "onnx", "yolo"],
        "alternative_app_slugs": ["onnx-runtime"],
        "homepage_url": "https://docs.openvino.ai",
        "versions": [
            {
                "version_constraint": ">= 2024.5",
                "os_platform": "windows",
                "sha256_hash": "8e503c612f1ba456789abcdef0123456789abcdef0123456789abcde2450",
                "publisher_signature": "CN=Intel Corporation",
                "deploy_method": "self_service",
                "install_command": "pip install openvino openvino-dev",
                "install_checklist": [
                    "Cài đặt trong môi trường Miniforge riêng của dự án.",
                    "Kiểm tra thiết bị suy luận khả dụng (CPU, GPU, NPU) bằng openvino.Core().available_devices.",
                ],
                "security_configs": [
                    "Tắt OpenVINO telemetry nếu bật mặc định khi sử dụng CLI công cụ chuyển đổi.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 3.1", "Công cụ tối ưu hóa suy luận Edge chuẩn hóa mã nguồn mở (Apache 2.0)."),
        ],
    },
    {
        "name": "ONNX Runtime",
        "slug": "onnx-runtime",
        "vendor": "Microsoft & ONNX Community",
        "category": "Computer Vision - Inference & Edge",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (MIT)",
        "description": "Engine suy luận đa nền tảng hỗ trợ CPU, CUDA, TensorRT, DirectML và CoreML cho mô hình Computer Vision định dạng ONNX an toàn.",
        "usage_notes": "Định dạng triển khai mô hình chuẩn được khuyến nghị để tránh phụ thuộc Pickle khi đóng gói production.",
        "allowed_departments": ["All"],
        "tags": ["computer vision", "cv", "onnx", "onnxruntime", "inference", "deployment", "cross-platform", "directml"],
        "alternative_app_slugs": ["intel-openvino-toolkit"],
        "homepage_url": "https://onnxruntime.ai",
        "versions": [
            {
                "version_constraint": ">= 1.19.0",
                "os_platform": "windows",
                "sha256_hash": "9f614d72302cb56789abcdef0123456789abcdef0123456789abcde1190",
                "publisher_signature": "PyPI / GitHub Microsoft Official Release",
                "deploy_method": "self_service",
                "install_command": "pip install onnxruntime-gpu",
                "install_checklist": [
                    "Chọn bản `onnxruntime-gpu` cho máy có CUDA hoặc `onnxruntime-directml` cho GPU Windows đa hãng.",
                    "Kiểm chứng đầu ra mô hình ONNX so với mô hình gốc trước khi triển khai.",
                ],
                "security_configs": [
                    "Kiểm tra mã băm SHA-256 của tệp mô hình .onnx trước khi nạp vào dịch vụ production.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 2.1", "Ưu tiên triển khai mô hình ở định dạng ONNX thay vì tệp Pickle (.pkl/.pt)."),
        ],
    },
    {
        "name": "Miniforge (Conda / Mamba)",
        "slug": "miniforge",
        "vendor": "conda-forge Community",
        "category": "Computer Vision - Environment",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (BSD-3-Clause)",
        "description": "Trình quản lý môi trường Python/C++ mã nguồn mở (Conda + Mamba) sử dụng hoàn toàn kênh conda-forge, thay thế hợp lệ cho Anaconda Distribution.",
        "usage_notes": "Phần mềm quản lý môi trường Python bắt buộc cho các nhóm AI/Computer Vision để tránh vi phạm bản quyền thương mại Anaconda.",
        "allowed_departments": ["All"],
        "tags": ["computer vision", "cv", "python", "conda", "mamba", "miniforge", "environment", "thay the anaconda"],
        "alternative_app_slugs": [],
        "homepage_url": "https://github.com/conda-forge/miniforge",
        "versions": [
            {
                "version_constraint": ">= 24.9.0",
                "os_platform": "windows",
                "sha256_hash": "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e72490",
                "publisher_signature": "GitHub conda-forge Official Release",
                "deploy_method": "winget",
                "install_command": "winget install --id CondaForge.Miniforge3 --exact --silent",
                "install_checklist": [
                    "Gỡ bỏ Anaconda/Miniconda kênh defaults nếu đang tồn tại trên máy.",
                    "Cài đặt Miniforge3 ở phạm vi User (không cần quyền Local Admin).",
                    "Xác minh cấu hình `.condarc` chỉ sử dụng kênh `conda-forge`.",
                ],
                "security_configs": [
                    "Không thêm kênh `defaults` (repo.anaconda.com) vào tệp cấu hình `.condarc`.",
                ],
            },
            {
                "version_constraint": ">= 24.9.0",
                "os_platform": "linux",
                "sha256_hash": "2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e72491",
                "publisher_signature": "GitHub conda-forge SHA256 Verified",
                "deploy_method": "manual",
                "install_command": "bash Miniforge3-Linux-x86_64.sh -b -p $HOME/miniforge3",
                "install_checklist": [
                    "Kiểm tra SHA-256 của script cài đặt trước khi chạy.",
                ],
                "security_configs": [
                    "Chỉ cài gói từ conda-forge và PyPI mirror nội bộ.",
                ],
            },
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 1.2", "Miniforge là lựa chọn thay thế bắt buộc cho Anaconda Distribution trên toàn công ty."),
        ],
    },
    {
        "name": "Anaconda Distribution",
        "slug": "anaconda-distribution",
        "vendor": "Anaconda Inc.",
        "category": "Computer Vision - Environment",
        "status": "blocked",
        "risk_level": "high",
        "license_type": "Commercial Paid Required (>200 employees)",
        "description": "Bản phân phối Python/Conda thương mại sử dụng kênh defaults của Anaconda Inc. Bị cấm cài đặt do yêu cầu mua bản quyền doanh nghiệp trả phí.",
        "usage_notes": "BỊ CẤM (Blocked). Toàn bộ kỹ sư AI/CV sử dụng Miniforge (conda-forge) thay thế.",
        "allowed_departments": [],
        "tags": ["computer vision", "cv", "anaconda", "conda", "python", "blocked", "license risk"],
        "alternative_app_slugs": ["miniforge"],
        "homepage_url": "https://www.anaconda.com",
        "versions": [
            {
                "version_constraint": "ALL VERSIONS BLOCKED",
                "os_platform": "windows",
                "sha256_hash": "",
                "publisher_signature": "CN=Anaconda, Inc.",
                "deploy_method": "gpo",
                "install_command": "",
                "install_checklist": [
                    "Gỡ cài đặt Anaconda Distribution và xóa kênh repo.anaconda.com khỏi .condarc.",
                    "Chuyển sang Miniforge3 (conda-forge).",
                ],
                "security_configs": [
                    "Chặn truy cập tải gói từ repo.anaconda.com trên Proxy nếu doanh nghiệp không có hợp đồng bản quyền.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 1.2", "Cấm cài đặt Anaconda Distribution không bản quyền; bắt buộc chuyển sang Miniforge."),
            ("IT-LIC-03", "Điều 1.1", "Cấm sử dụng gói miễn phí chỉ dành cho cá nhân trong môi trường doanh nghiệp."),
        ],
    },
    {
        "name": "PyCharm Community Edition",
        "slug": "pycharm-community",
        "vendor": "JetBrains s.r.o.",
        "category": "Computer Vision - IDE & Notebook",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (Apache 2.0)",
        "description": "IDE phát triển Python mạnh mẽ hỗ trợ gỡ lỗi trực quan mảng NumPy/Tensor, tích hợp Git và quản lý môi trường Miniforge cho dự án Computer Vision.",
        "usage_notes": "Sử dụng bản Community miễn phí (Apache 2.0). Nếu cần bản Professional phải gửi yêu cầu cấp bản quyền qua IT Asset.",
        "allowed_departments": ["AI / Computer Vision", "Engineering", "R&D", "Data"],
        "tags": ["computer vision", "cv", "ide", "python", "pycharm", "jetbrains", "debug", "numpy"],
        "alternative_app_slugs": ["visual-studio-code"],
        "homepage_url": "https://www.jetbrains.com/pycharm",
        "versions": [
            {
                "version_constraint": ">= 2024.3",
                "os_platform": "windows",
                "sha256_hash": "3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e720243",
                "publisher_signature": "CN=JetBrains s.r.o., O=JetBrains s.r.o., C=CZ",
                "deploy_method": "intune",
                "install_command": "winget install --id JetBrains.PyCharm.Community --exact --silent",
                "install_checklist": [
                    "Cài đặt bản Community Edition từ Software Center / Winget.",
                    "Trỏ Python Interpreter về môi trường Miniforge của dự án.",
                ],
                "security_configs": [
                    "Tắt Send Anonymous Usage Statistics và không cài AI Assistant plugin ngoài luồng.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 3.1", "IDE Python chuẩn hóa mã nguồn mở cho nhóm Computer Vision."),
        ],
    },
    {
        "name": "CMake",
        "slug": "cmake",
        "vendor": "Kitware Inc.",
        "category": "Computer Vision - Build & C++",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (BSD-3-Clause)",
        "description": "Hệ thống sinh cấu hình biên dịch C/C++ thiết yếu để build OpenCV kèm CUDA, Open3D, PCL, ONNX Runtime và TensorRT plugin hiệu năng cao.",
        "usage_notes": "Cài đặt cùng Visual Studio Build Tools trên Windows hoặc GCC/Ninja trên Linux.",
        "allowed_departments": ["AI / Computer Vision", "Engineering", "R&D"],
        "tags": ["computer vision", "cv", "cmake", "c++", "opencv", "build", "cuda", "compile"],
        "alternative_app_slugs": [],
        "homepage_url": "https://cmake.org",
        "versions": [
            {
                "version_constraint": ">= 3.29.0",
                "os_platform": "windows",
                "sha256_hash": "4d5e6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e73290",
                "publisher_signature": "CN=Kitware, Inc.",
                "deploy_method": "winget",
                "install_command": "winget install --id Kitware.CMake --exact --silent",
                "install_checklist": [
                    "Cài đặt qua Winget và thêm CMake vào PATH hệ thống.",
                    "Kiểm tra bằng lệnh `cmake --version`.",
                ],
                "security_configs": [
                    "Chỉ tải nguồn OpenCV/thư viện phụ thuộc từ repository chính thức đã kiểm tra hash.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 2.2", "Công cụ biên dịch chuẩn khi build OpenCV CUDA và thư viện C++ Computer Vision."),
        ],
    },
    {
        "name": "Visual Studio Build Tools (MSVC)",
        "slug": "visual-studio-build-tools",
        "vendor": "Microsoft Corporation",
        "category": "Computer Vision - Build & C++",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Free (with valid VS/Open-Source build terms)",
        "description": "Bộ trình biên dịch C++ MSVC và Windows SDK bắt buộc cho CUDA nvcc, PyTorch C++ extensions, OpenCV C++ và các gói wheel AI trên Windows.",
        "usage_notes": "Chỉ chọn workload 'Desktop development with C++' để tiết kiệm dung lượng ổ đĩa. Yêu cầu quyền triển khai của IT Ops khi cài đặt lần đầu.",
        "allowed_departments": ["AI / Computer Vision", "Engineering", "R&D"],
        "tags": ["computer vision", "cv", "msvc", "c++", "visual studio", "build tools", "cuda", "windows sdk"],
        "alternative_app_slugs": [],
        "homepage_url": "https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022",
        "versions": [
            {
                "version_constraint": ">= 2022 (17.10+)",
                "os_platform": "windows",
                "sha256_hash": "5e6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e71710",
                "publisher_signature": "CN=Microsoft Corporation",
                "deploy_method": "intune",
                "install_command": "winget install --id Microsoft.VisualStudio.2022.BuildTools --override \"--quiet --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended\"",
                "install_checklist": [
                    "Triển khai qua Intune hoặc IT Ops (cần quyền hệ thống cho Windows SDK).",
                    "Đảm bảo phiên bản MSVC nằm trong danh sách hỗ trợ của CUDA Toolkit đang dùng.",
                ],
                "security_configs": [
                    "Bật cập nhật bảo mật định kỳ cho Windows SDK và MSVC runtime qua Windows Update / WSUS.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 2.2", "Kiểm tra tương thích phiên bản MSVC với CUDA Toolkit trên Windows."),
            ("IT-OPS-02", "Điều 1.2", "Triển khai qua Intune/IT Ops do yêu cầu quyền Administrator."),
        ],
    },
    {
        "name": "CVAT (Self-Hosted)",
        "slug": "cvat-self-hosted",
        "vendor": "CVAT.ai (Open Source)",
        "category": "Computer Vision - Annotation & Labeling",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (MIT)",
        "description": "Nền tảng gán nhãn ảnh & video chuẩn doanh nghiệp (Bounding Box, Polygon, Polyline, Keypoints, 3D Cuboid, Tracking) chạy hoàn toàn trên hạ tầng nội bộ.",
        "usage_notes": "Triển khai qua Docker nội bộ trong mạng VLAN R&D. Không sử dụng bản app.cvat.ai công cộng cho dữ liệu ảnh bí mật của công ty.",
        "allowed_departments": ["AI / Computer Vision", "R&D", "Data", "QA"],
        "tags": ["computer vision", "cv", "cvat", "labeling", "annotation", "gan nhan", "yolo", "coco", "segmentation", "video"],
        "alternative_app_slugs": ["label-studio", "x-anylabeling"],
        "homepage_url": "https://www.cvat.ai",
        "versions": [
            {
                "version_constraint": ">= 2.18.0",
                "os_platform": "linux",
                "sha256_hash": "6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e72180",
                "publisher_signature": "Official CVAT Docker Image (Internal Mirror)",
                "deploy_method": "manual",
                "install_command": "docker compose -f docker-compose.yml up -d",
                "install_checklist": [
                    "Triển khai trên máy chủ nội bộ đã cấu hình HTTPS và xác thực SSO/LDAP.",
                    "Gắn ổ lưu trữ NAS/MinIO nội bộ để không lộ dữ liệu ảnh ra Internet.",
                    "Tích hợp Nuclio tự động gán nhãn (SAM / YOLO) chỉ dùng trọng số lưu nội bộ.",
                ],
                "security_configs": [
                    "Tắt đăng ký tài khoản tự do (CVAT_ALLOW_SIGNUP=false).",
                    "Bật sao lưu định kỳ PostgreSQL và tệp nhãn theo lịch backup nội bộ.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 1.1", "Nền tảng gán nhãn nội bộ chuẩn hóa, tuyệt đối không đẩy dữ liệu lên dịch vụ cloud công cộng."),
        ],
    },
    {
        "name": "Label Studio (Self-Hosted)",
        "slug": "label-studio",
        "vendor": "HumanSignal (Open Source)",
        "category": "Computer Vision - Annotation & Labeling",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (Apache 2.0)",
        "description": "Công cụ gán nhãn đa phương thức mã nguồn mở hỗ trợ phân loại ảnh, nhận diện đối tượng, phân vùng ngữ nghĩa, OCR và kết nối ML Backend cục bộ.",
        "usage_notes": "Chạy trên localhost hoặc máy chủ nội bộ. Tắt telemetry mặc định bằng biến môi trường trước khi khởi chạy.",
        "allowed_departments": ["AI / Computer Vision", "R&D", "Data", "QA"],
        "tags": ["computer vision", "cv", "label studio", "labeling", "annotation", "gan nhan", "ocr", "segmentation", "dataset"],
        "alternative_app_slugs": ["cvat-self-hosted", "x-anylabeling"],
        "homepage_url": "https://labelstud.io",
        "versions": [
            {
                "version_constraint": ">= 1.13.0",
                "os_platform": "windows",
                "sha256_hash": "708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e71130",
                "publisher_signature": "PyPI HumanSignal Official Package",
                "deploy_method": "self_service",
                "install_command": "pip install label-studio",
                "install_checklist": [
                    "Cài đặt trong môi trường Miniforge riêng.",
                    "Khởi chạy trên cổng nội bộ và cấu hình thư mục dữ liệu cục bộ đã mã hóa.",
                ],
                "security_configs": [
                    "Đặt biến môi trường `LABEL_STUDIO_COLLECT_ANALYTICS=false` để tắt telemetry.",
                    "Đặt `LABEL_STUDIO_DISABLE_SIGNUP_WITHOUT_LINK=true` khi chạy chế độ nhóm.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 1.1", "Công cụ gán nhãn cục bộ/nội bộ được phê duyệt cho dữ liệu ảnh và OCR."),
        ],
    },
    {
        "name": "X-AnyLabeling",
        "slug": "x-anylabeling",
        "vendor": "CVHub Open Source",
        "category": "Computer Vision - Annotation & Labeling",
        "status": "conditional",
        "risk_level": "medium",
        "license_type": "Open Source (GPL-3.0)",
        "description": "Ứng dụng desktop gán nhãn ảnh tích hợp sẵn tự động gán nhãn bằng AI cục bộ (Segment Anything/SAM, YOLOv8/v11, GroundingDINO qua ONNX Runtime).",
        "usage_notes": "Có điều kiện: chỉ sử dụng tệp trọng số ONNX đã được kiểm duyệt trong kho nội bộ, không tự động tải mô hình từ nguồn không tin cậy.",
        "allowed_departments": ["AI / Computer Vision", "R&D"],
        "tags": ["computer vision", "cv", "anylabeling", "labelme", "sam", "yolo", "auto labeling", "gan nhan", "desktop"],
        "alternative_app_slugs": ["cvat-self-hosted", "label-studio"],
        "homepage_url": "https://github.com/CVHub520/X-AnyLabeling",
        "versions": [
            {
                "version_constraint": ">= 2.4.0",
                "os_platform": "windows",
                "sha256_hash": "8192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e72400",
                "publisher_signature": "GitHub CVHub520 Release (Internal Verified)",
                "deploy_method": "self_service",
                "install_command": "pip install x-anylabeling-cpu",
                "install_checklist": [
                    "Tải bản đóng gói hoặc cài qua môi trường Miniforge nội bộ.",
                    "Chép sẵn tệp trọng số ONNX (SAM/YOLO) từ kho model nội bộ vào thư mục `xanylabeling_data/models`.",
                ],
                "security_configs": [
                    "Chạy ở chế độ offline khi gán nhãn bộ dữ liệu nhạy cảm.",
                    "Không lưu dự án gán nhãn trên ổ đĩa chia sẻ công cộng không mã hóa.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 1.1", "Sử dụng ở chế độ offline nội bộ để gán nhãn dữ liệu hình ảnh."),
            ("IT-CV-05", "Điều 2.1", "Chỉ nạp trọng số ONNX đã qua kiểm duyệt."),
        ],
    },
    {
        "name": "FiftyOne",
        "slug": "fiftyone",
        "vendor": "Voxel51 Inc.",
        "category": "Computer Vision - Dataset & Evaluation",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (Apache 2.0)",
        "description": "Công cụ trực quan hóa, lọc lỗi gán nhãn, đánh giá mAP/IoU và phân tích phân bố embedding cho tập dữ liệu ảnh và video quy mô lớn.",
        "usage_notes": "Chạy hoàn toàn cục bộ trên trình duyệt (localhost:5151). Tắt gửi thống kê sử dụng theo chuẩn bảo mật.",
        "allowed_departments": ["AI / Computer Vision", "R&D", "Data"],
        "tags": ["computer vision", "cv", "fiftyone", "dataset", "evaluation", "map", "iou", "visualization", "voxel51"],
        "alternative_app_slugs": [],
        "homepage_url": "https://docs.voxel51.com",
        "versions": [
            {
                "version_constraint": ">= 1.0.0",
                "os_platform": "windows",
                "sha256_hash": "92a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e71000",
                "publisher_signature": "PyPI Voxel51 Official Package",
                "deploy_method": "self_service",
                "install_command": "pip install fiftyone",
                "install_checklist": [
                    "Cài đặt trong môi trường Miniforge của dự án.",
                    "Chỉ bind giao diện web trên `127.0.0.1` khi phân tích dữ liệu cục bộ.",
                ],
                "security_configs": [
                    "Đặt `FIFTYONE_DO_NOT_TRACK=true` trong biến môi trường hệ thống.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 3.1", "Công cụ kiểm thử chất lượng tập dữ liệu CV chuẩn hóa mã nguồn mở."),
        ],
    },
    {
        "name": "Netron",
        "slug": "netron",
        "vendor": "Lutz Roeder",
        "category": "Computer Vision - Model Inspection",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (MIT)",
        "description": "Ứng dụng desktop trực quan hóa đồ thị kiến trúc mạng nơ-ron (ONNX, TensorRT, OpenVINO IR, TFLite, CoreML, PyTorch) hoạt động hoàn toàn offline.",
        "usage_notes": "Ưu tiên cài bản Desktop Offline thay vì mở trang web công cộng khi kiểm tra kiến trúc mô hình độc quyền của công ty.",
        "allowed_departments": ["All"],
        "tags": ["computer vision", "cv", "netron", "onnx", "model viewer", "neural network", "graph", "architecture"],
        "alternative_app_slugs": [],
        "homepage_url": "https://netron.app",
        "versions": [
            {
                "version_constraint": ">= 7.9.0",
                "os_platform": "windows",
                "sha256_hash": "a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e77900",
                "publisher_signature": "GitHub lutzroeder/netron Official Release",
                "deploy_method": "winget",
                "install_command": "winget install --id LutzRoeder.Netron --exact --silent",
                "install_checklist": [
                    "Cài đặt bản Desktop offline qua Winget hoặc Software Center.",
                    "Kiểm tra input/output tensor và các lớp operator của mô hình .onnx trước khi deploy.",
                ],
                "security_configs": [
                    "Sử dụng bản Desktop nội bộ, không tải tệp mô hình lên công cụ web bên thứ ba.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 2.1", "Kiểm tra cấu trúc mô hình ONNX bằng Netron trước khi triển khai suy luận."),
        ],
    },
    {
        "name": "FFmpeg",
        "slug": "ffmpeg",
        "vendor": "FFmpeg Project",
        "category": "Computer Vision - Media & Frame Processing",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (LGPL / GPL)",
        "description": "Bộ công cụ dòng lệnh xử lý video, luồng camera RTSP, trích xuất khung hình (frame extraction) và chuyển đổi codec (H.264/H.265/NVENC) cho pipeline CV.",
        "usage_notes": "Kiểm tra giấy phép LGPL vs GPL nếu đóng gói nhị phân FFmpeg kèm sản phẩm thương mại phân phối ra ngoài.",
        "allowed_departments": ["All"],
        "tags": ["computer vision", "cv", "ffmpeg", "video", "rtsp", "frame", "codec", "h264", "nvenc", "media"],
        "alternative_app_slugs": [],
        "homepage_url": "https://ffmpeg.org",
        "versions": [
            {
                "version_constraint": ">= 7.1",
                "os_platform": "windows",
                "sha256_hash": "b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e77100",
                "publisher_signature": "Gyan.dev / BtbN Verified Release",
                "deploy_method": "winget",
                "install_command": "winget install --id Gyan.FFmpeg --exact --silent",
                "install_checklist": [
                    "Cài đặt qua Winget và xác nhận `ffmpeg -version` hoạt động.",
                    "Cập nhật định kỳ để vá lỗ hổng bảo mật giải mã codec.",
                ],
                "security_configs": [
                    "Không truyền thông tin đăng nhập RTSP (`rtsp://user:pass@...`) dưới dạng hardcode trong script commit lên Git.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 3.1", "Công cụ xử lý video & luồng camera chuẩn hóa cho nhóm Computer Vision."),
        ],
    },
    {
        "name": "VLC Media Player",
        "slug": "vlc-media-player",
        "vendor": "VideoLAN",
        "category": "Computer Vision - Media & Frame Processing",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (GPL-2.0)",
        "description": "Trình phát đa phương tiện hỗ trợ kiểm tra nhanh luồng camera IP/RTSP, thông số codec, tốc độ khung hình (FPS) và kiểm thử video đầu ra mô hình CV.",
        "usage_notes": "Luôn cập nhật phiên bản mới nhất (>= 3.0.21) để vá các lỗ hổng xử lý tệp media.",
        "allowed_departments": ["All"],
        "tags": ["computer vision", "cv", "vlc", "rtsp", "camera", "video", "stream", "player"],
        "alternative_app_slugs": [],
        "homepage_url": "https://www.videolan.org/vlc/",
        "versions": [
            {
                "version_constraint": ">= 3.0.21",
                "os_platform": "windows",
                "sha256_hash": "c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e73021",
                "publisher_signature": "CN=VideoLAN, O=VideoLAN, C=FR",
                "deploy_method": "intune",
                "install_command": "winget install --id VideoLAN.VLC --exact --silent",
                "install_checklist": [
                    "Cài đặt qua Software Center / Winget và xác minh chữ ký số VideoLAN.",
                ],
                "security_configs": [
                    "Tắt tự động tải metadata ảnh bìa qua mạng khi mở tệp video nội bộ.",
                ],
            }
        ],
        "policy_links": [
            ("IT-OPS-02", "Điều 1.1", "Kiểm tra chữ ký số VideoLAN và duy trì bản vá mới nhất."),
        ],
    },
    {
        "name": "CloudCompare",
        "slug": "cloudcompare",
        "vendor": "CloudCompare Open Source",
        "category": "Computer Vision - 3D & Point Cloud",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (GPL-2.0)",
        "description": "Phần mềm xử lý, căn chỉnh (ICP registration) và trực quan hóa đám mây điểm 3D (LiDAR, RGB-D, .ply, .pcd, .las) cho bài toán 3D Computer Vision & Robotics.",
        "usage_notes": "Hoạt động hoàn toàn offline trên máy trạm kỹ thuật.",
        "allowed_departments": ["AI / Computer Vision", "R&D", "Engineering"],
        "tags": ["computer vision", "cv", "3d", "point cloud", "lidar", "ply", "pcd", "las", "cloudcompare", "robotics"],
        "alternative_app_slugs": ["meshlab"],
        "homepage_url": "https://www.cloudcompare.org",
        "versions": [
            {
                "version_constraint": ">= 2.13.2",
                "os_platform": "windows",
                "sha256_hash": "d6e7f8091a2b3c4d5e6f708192a3b4c5d6e72132",
                "publisher_signature": "CloudCompare Official Release",
                "deploy_method": "self_service",
                "install_command": "winget install --id CloudCompare.CloudCompare --exact --silent",
                "install_checklist": [
                    "Cài đặt qua Software Center / Winget.",
                    "Kiểm tra hỗ trợ OpenGL của driver GPU khi mở đám mây điểm lớn.",
                ],
                "security_configs": [
                    "Lưu dữ liệu quét 3D nội bộ trên ổ đĩa đã mã hóa BitLocker.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 3.1", "Công cụ phân tích 3D Point Cloud chuẩn hóa mã nguồn mở."),
        ],
    },
    {
        "name": "MeshLab",
        "slug": "meshlab",
        "vendor": "ISTI - CNR",
        "category": "Computer Vision - 3D & Point Cloud",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (GPL-3.0)",
        "description": "Công cụ mã nguồn mở xử lý lưới đa giác 3D (3D mesh), tái tạo bề mặt (Poisson reconstruction), lọc nhiễu và kiểm tra mô hình photogrammetry/NeRF/3DGS.",
        "usage_notes": "Chạy hoàn toàn offline, phù hợp kiểm thử đầu ra các bài toán 3D Vision.",
        "allowed_departments": ["AI / Computer Vision", "R&D", "Engineering"],
        "tags": ["computer vision", "cv", "3d", "mesh", "meshlab", "photogrammetry", "nerf", "obj", "stl", "ply"],
        "alternative_app_slugs": ["cloudcompare"],
        "homepage_url": "https://www.meshlab.net",
        "versions": [
            {
                "version_constraint": ">= 2023.12",
                "os_platform": "windows",
                "sha256_hash": "e7f8091a2b3c4d5e6f708192a3b4c5d6e7202312",
                "publisher_signature": "CNR-ISTI Visual Computing Lab Official Release",
                "deploy_method": "self_service",
                "install_command": "winget install --id ISTI-CNR.MeshLab --exact --silent",
                "install_checklist": [
                    "Cài đặt qua Winget / Software Center.",
                ],
                "security_configs": [
                    "Chỉ mở tệp 3D từ nguồn dự án nội bộ đã kiểm tra.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 3.1", "Công cụ xử lý lưới 3D chuẩn hóa mã nguồn mở."),
        ],
    },
    {
        "name": "GIMP",
        "slug": "gimp",
        "vendor": "GIMP Development Team",
        "category": "Computer Vision - Image Inspection",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (GPL-3.0)",
        "description": "Phần mềm biên tập và kiểm tra ảnh raster mã nguồn mở hỗ trợ kiểm tra từng kênh màu (RGB/Alpha), tạo và chỉnh sửa mask phân vùng ảnh (segmentation mask).",
        "usage_notes": "Phần mềm chỉnh sửa ảnh & mask miễn phí thay thế Photoshop cho đội ngũ kỹ sư CV.",
        "allowed_departments": ["All"],
        "tags": ["computer vision", "cv", "gimp", "image", "mask", "segmentation", "raster", "xu ly anh"],
        "alternative_app_slugs": [],
        "homepage_url": "https://www.gimp.org",
        "versions": [
            {
                "version_constraint": ">= 2.10.38",
                "os_platform": "windows",
                "sha256_hash": "f8091a2b3c4d5e6f708192a3b4c5d6e721038",
                "publisher_signature": "GIMP Official Signed Installer",
                "deploy_method": "winget",
                "install_command": "winget install --id GIMP.GIMP --exact --silent",
                "install_checklist": [
                    "Cài đặt qua Winget / Software Center.",
                ],
                "security_configs": [
                    "Không cài plugin bên thứ ba chưa được thẩm định.",
                ],
            }
        ],
        "policy_links": [
            ("IT-OPS-02", "Điều 1.1", "Xác thực chữ ký số và tải từ nguồn chính thức."),
        ],
    },
    {
        "name": "Intel RealSense SDK 2.0",
        "slug": "intel-realsense-sdk",
        "vendor": "Intel Corporation",
        "category": "Computer Vision - Camera & Sensor SDK",
        "status": "conditional",
        "risk_level": "medium",
        "license_type": "Open Source (Apache 2.0)",
        "description": "Bộ SDK, driver thiết bị và RealSense Viewer cho camera chiều sâu RGB-D (D435/D455/L515) phục vụ đo đạc 3D, SLAM và Robotics.",
        "usage_notes": "Có điều kiện: cần IT Ops cài đặt driver USB/UDEV và chỉ kết nối thiết bị camera tài sản công ty.",
        "allowed_departments": ["AI / Computer Vision", "R&D"],
        "tags": ["computer vision", "cv", "camera", "rgbd", "depth", "realsense", "intel", "3d", "slam", "sdk"],
        "alternative_app_slugs": [],
        "homepage_url": "https://github.com/IntelRealSense/librealsense",
        "versions": [
            {
                "version_constraint": ">= 2.55.1",
                "os_platform": "windows",
                "sha256_hash": "091a2b3c4d5e6f708192a3b4c5d6e72551",
                "publisher_signature": "CN=Intel Corporation",
                "deploy_method": "intune",
                "install_command": "winget install --id Intel.RealSenseSDK --exact --silent",
                "install_checklist": [
                    "IT Ops cài đặt gói SDK và cập nhật firmware camera trong phòng lab.",
                    "Kiểm tra luồng RGB + Depth hoạt động trên RealSense Viewer.",
                ],
                "security_configs": [
                    "Chỉ cấp quyền thiết bị USB camera đã đăng ký mã tài sản (USB Whitelist).",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 3.2", "Cài đặt SDK camera công nghiệp qua IT Ops do yêu cầu driver hệ thống."),
        ],
    },
    {
        "name": "Basler pylon Camera Software Suite",
        "slug": "basler-pylon-sdk",
        "vendor": "Basler AG",
        "category": "Computer Vision - Camera & Sensor SDK",
        "status": "conditional",
        "risk_level": "medium",
        "license_type": "Free (Basler EULA)",
        "description": "Bộ SDK, GigE/USB3 driver và pylon Viewer cho camera công nghiệp Basler trong các hệ thống kiểm tra quang học tự động (AOI / Machine Vision).",
        "usage_notes": "Có điều kiện: yêu cầu cài đặt GigE Filter Driver qua IT Ops và tách mạng camera công nghiệp vào VLAN riêng không nối trực tiếp Internet.",
        "allowed_departments": ["AI / Computer Vision", "R&D", "Engineering"],
        "tags": ["computer vision", "cv", "camera", "industrial", "basler", "pylon", "gige", "aoi", "machine vision", "sdk"],
        "alternative_app_slugs": [],
        "homepage_url": "https://www.baslerweb.com/en/software/pylon/",
        "versions": [
            {
                "version_constraint": ">= 7.5.0",
                "os_platform": "windows",
                "sha256_hash": "1a2b3c4d5e6f708192a3b4c5d6e77500",
                "publisher_signature": "CN=Basler AG, O=Basler AG, C=DE",
                "deploy_method": "intune",
                "install_command": "Basler_pylon_7.5.0_x64_setup.exe /quiet",
                "install_checklist": [
                    "IT Ops triển khai gói cài đặt kèm GigE Vision Filter Driver.",
                    "Cấu hình Jumbo Frames (MTU 9000) trên card mạng chuyên dụng cho camera.",
                ],
                "security_configs": [
                    "Tách card mạng GigE camera khỏi mạng văn phòng chung (VLAN riêng).",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 3.2", "SDK camera công nghiệp bắt buộc triển khai qua IT Ops và tách VLAN GigE."),
        ],
    },
    {
        "name": "MLflow (Self-Hosted Tracking)",
        "slug": "mlflow",
        "vendor": "Linux Foundation / LF AI & Data",
        "category": "Computer Vision - MLOps & Tracking",
        "status": "approved",
        "risk_level": "low",
        "license_type": "Open Source (Apache 2.0)",
        "description": "Nền tảng theo dõi thử nghiệm huấn luyện (metrics mAP/Loss, hyperparameters), quản lý phiên bản mô hình và lưu trữ artifact trên máy chủ nội bộ.",
        "usage_notes": "Kết nối về MLflow Tracking Server nội bộ của công ty, không đẩy artifact mô hình lên dịch vụ tracking công cộng.",
        "allowed_departments": ["AI / Computer Vision", "R&D", "Data", "Engineering"],
        "tags": ["computer vision", "cv", "mlflow", "mlops", "tracking", "model registry", "experiment", "training"],
        "alternative_app_slugs": [],
        "homepage_url": "https://mlflow.org",
        "versions": [
            {
                "version_constraint": ">= 2.17.0",
                "os_platform": "windows",
                "sha256_hash": "2b3c4d5e6f708192a3b4c5d6e72170",
                "publisher_signature": "PyPI MLflow Official Package",
                "deploy_method": "self_service",
                "install_command": "pip install mlflow",
                "install_checklist": [
                    "Cài đặt client `mlflow` trong môi trường Miniforge.",
                    "Cấu hình biến môi trường `MLFLOW_TRACKING_URI` trỏ về server HTTPS nội bộ.",
                ],
                "security_configs": [
                    "Bật xác thực token/SSO khi đẩy model artifact lên Registry nội bộ.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 3.1", "Công cụ theo dõi huấn luyện và quản lý vòng đời mô hình chuẩn hóa nội bộ."),
        ],
    },
    {
        "name": "Roboflow Public Cloud (Free Tier)",
        "slug": "roboflow-public-cloud",
        "vendor": "Roboflow Inc.",
        "category": "Computer Vision - Annotation & Labeling",
        "status": "blocked",
        "risk_level": "critical",
        "license_type": "Public Cloud / Dataset Public Exposure",
        "description": "Nền tảng gán nhãn và quản lý dataset ảnh trên đám mây công cộng. Bản Free/Public công khai bộ dữ liệu tải lên, gây nguy cơ rò rỉ nghiêm trọng dữ liệu sản xuất và hình ảnh độc quyền.",
        "usage_notes": "BỊ CẤM (Blocked) đối với mọi dữ liệu hình ảnh công ty. Sử dụng CVAT (Self-Hosted) hoặc Label Studio nội bộ thay thế.",
        "allowed_departments": [],
        "tags": ["computer vision", "cv", "roboflow", "labeling", "annotation", "cloud", "blocked", "data leak"],
        "alternative_app_slugs": ["cvat-self-hosted", "label-studio", "x-anylabeling"],
        "homepage_url": "https://roboflow.com",
        "versions": [
            {
                "version_constraint": "PUBLIC CLOUD BLOCKED",
                "os_platform": "web",
                "sha256_hash": "",
                "publisher_signature": "",
                "deploy_method": "manual",
                "install_command": "",
                "install_checklist": [
                    "Không đăng tải bất kỳ ảnh/video nội bộ nào lên app.roboflow.com.",
                    "Chuyển toàn bộ dự án gán nhãn về CVAT Self-Hosted hoặc Label Studio nội bộ.",
                ],
                "security_configs": [
                    "Cảnh báo DLP / chặn upload tệp ảnh lên tên miền *.roboflow.com trên Proxy doanh nghiệp.",
                ],
            }
        ],
        "policy_links": [
            ("IT-CV-05", "Điều 1.1", "Cấm tuyệt đối tải dữ liệu hình ảnh nội bộ lên nền tảng gán nhãn công cộng."),
            ("IT-SEC-01", "Điều 2.2", "Chuyển đổi sang phần mềm thay thế nội bộ đã phê duyệt (CVAT / Label Studio)."),
        ],
    },
]
