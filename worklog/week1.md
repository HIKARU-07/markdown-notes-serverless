# WEEK 1 WORKLOG

## Thông tin dự án
- Dự án: Markdown Notes Application
- Nhóm: Serverless
- GVHD: Huỳnh Xuân Phụng
- Mã nguồn: https://github.com/HIKARU-07/markdown-notes-serverless

## Thành viên 1 — 25110197 (Trưởng nhóm) — Phụ trách AWS

| Công việc | Giờ | Trạng thái |
|---|---:|---|
| Khởi động AWS Learner Lab và kiểm tra môi trường (region `us-east-1`, IAM `LabRole`) | 1 | Completed |
| Tìm hiểu các dịch vụ AWS: S3, Lambda, DynamoDB, API Gateway, IAM LabRole, CloudWatch | 3 | Completed |
| Đề xuất kiến trúc tổng thể hệ thống | 2.5 | Completed |
| Tạo S3 Bucket và 2 bảng DynamoDB, gắn tag | 2.5 | Completed |
| Ghi lại các bước cấu hình, chụp ảnh minh chứng | 2.5 | Completed |
| Tổng hợp tiến độ, kiểm tra công việc của nhóm | 1.5 | Completed |
| Tổng | 13 | |

Sản phẩm bàn giao: `docs/architecture.md`, sơ đồ kiến trúc, thư mục minh chứng `evidence/`, phần báo cáo tìm hiểu AWS.

## Thành viên 2 — 25110205 — Phụ trách thiết kế hệ thống

| Công việc | Giờ | Trạng thái |
|---|---:|---|
| Phân tích yêu cầu chức năng của ứng dụng ghi chú Markdown | 1.5 | Completed |
| Tìm hiểu cách lưu nội dung Markdown và file đính kèm | 1.5 | Completed |
| Thiết kế cấu trúc dữ liệu DynamoDB | 2.5 | Completed |
| Tìm hiểu thuật toán Inverted Index và TF-IDF | 3 | Completed |
| Đề xuất các API CRUD và API tìm kiếm | 2 | Completed |
| Tạo cấu trúc thư mục Backend và Frontend trên GitHub, viết README | 1.5 | Completed |
| Tổng | 12 | |

Sản phẩm bàn giao: `docs/data-model.md`, `docs/api-spec.md`, `backend/README.md`, `frontend/README.md`, phần báo cáo thuật toán tìm kiếm.

## Kết quả tuần
- Khởi động Learner Lab; dùng region `us-east-1` và `LabRole`, không tạo IAM user/role mới.
- Tạo bucket S3 `markdown-notes-serverless-25110197`: bật Block Public Access, mã hóa mặc định SSE-S3.
- Tạo bảng DynamoDB `MarkdownNotes` (GSI `UserIndex`) và `MarkdownInvertedIndex` (GSI `NoteIdIndex`, KEYS_ONLY), chế độ on-demand.
- Gắn tag `Project = MarkdownNotes`, `Owner = 25110197` cho S3 và hai bảng.
- Thiết kế kiến trúc, mô hình dữ liệu, đặc tả API (CRUD, tìm kiếm, tệp đính kèm bằng presigned URL).
- Thiết kế thuật toán tìm kiếm: Inverted Index + TF-IDF, hỗ trợ tách từ và bigram cho tiếng Việt.
- Tạo cấu trúc thư mục Backend/Frontend trên GitHub.
- Thu thập ảnh minh chứng và lưu trong thư mục `evidence/`.

## Sử dụng AI
- Công cụ: Claude (Claude Sonnet) và ChatGPT (GPT-6).
- Claude: rà soát bố cục repo, kiểm tra ảnh minh chứng, vẽ sơ đồ draw.io, soạn và chỉnh tài liệu trong `docs/`, soạn mẫu báo cáo và worklog.
- ChatGPT: nhận xét hướng triển khai, chỉ ra thiếu sót và đề xuất cải thiện, soạn nháp tài liệu kiến trúc.
- Phần nhóm tự làm: tạo tài nguyên trên AWS Console, chạy lệnh CLI trên CloudShell, chụp và đặt tên ảnh minh chứng, đọc lại và chỉnh sửa tài liệu cho khớp thực tế, điền số giờ, đưa mã nguồn lên GitHub.
- Cam kết: nhóm hiểu và giải trình được toàn bộ cấu hình và code.

## Khó khăn
- Không dùng được OpenSearch nên phải tự thiết kế Inverted Index trên DynamoDB để tìm kiếm không phải quét cả bảng.
- Bảng chỉ mục khóa theo `token` nên không tìm ngược theo `noteId`; đã thêm GSI `NoteIdIndex` và tạo lại với projection `KEYS_ONLY` (lúc 02:35, 11-12-2026) để giảm dung lượng lưu trữ.
- Tính TF-IDF cần `N` và `df`; thiết kế lấy `df` bằng `Query` với `Select = COUNT`, `N` lưu trong một item đếm, sẽ kiểm chứng ở tuần 2.
- Tiếng Việt không tách từ đơn giản bằng khoảng trắng nên dùng tokenizer có bigram.
- Ràng buộc của Learner Lab: chỉ dùng LabRole, region `us-east-1`/`us-west-2`, có giới hạn ngân sách.
- Tài liệu ban đầu dùng tên cũ (`NotesMetadata`, `InvertedIndex`) nên đã đồng bộ lại theo tên tài nguyên thật.

## Kế hoạch tuần 2
- Cài đặt CRUD API (Lambda + API Gateway).
- Tích hợp S3 và DynamoDB, presigned URL cho tệp đính kèm.
- Lambda `indexer` và Inverted Index cơ bản, tính TF-IDF.
