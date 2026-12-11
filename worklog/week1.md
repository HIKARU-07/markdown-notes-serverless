# WEEK 1 WORKLOG

## Thông tin dự án
- Dự án: Markdown Notes Application
- Nhóm: Serverless
- GVHD: Huỳnh Xuân Phụng

## Thành viên 1 — 25110197 (Trưởng nhóm)
| Công việc | Giờ | Trạng thái |
|---|---:|---|
| [điền việc thật, ví dụ: tìm hiểu S3, DynamoDB, API Gateway, Lambda] | [giờ thật] | Completed |
| [ví dụ: tạo S3 bucket, 2 bảng DynamoDB, gắn tag] | [giờ thật] | Completed |
| [ví dụ: viết docs, tokenizer, push Git] | [giờ thật] | Completed |
| **Tổng** | **[tổng]** | |

## Thành viên 2 — 25110205
| Công việc | Giờ | Trạng thái |
|---|---:|---|
| [điền việc thật của thành viên 2] | [giờ thật] | Completed |
| **Tổng** | **[tổng]** | |

## Kết quả tuần
- Tạo bucket S3 `markdown-notes-serverless-25110197` tại `us-east-1`, bật Block Public Access, mã hóa mặc định SSE-S3.
- Tạo bảng DynamoDB `MarkdownNotes` (GSI `UserIndex`) và `MarkdownInvertedIndex` (GSI `NoteIdIndex`, KEYS_ONLY), chế độ on-demand.
- Gắn tag `Project = MarkdownNotes`, `Owner = 25110197` cho S3 và hai bảng.
- Sử dụng LabRole, không tạo IAM user/role mới.
- Hoàn thành tài liệu: kiến trúc, mô hình dữ liệu, đặc tả API, sơ đồ kiến trúc tuần 1.
- Viết module tách từ `tokenizer` và test đơn vị.
- Thu thập 11 ảnh minh chứng (xem `evidence/week1/README.md`).

## Sử dụng AI
- Công cụ: Claude [bổ sung nếu dùng thêm công cụ khác]
- Phần được hỗ trợ: rà soát bố cục repo, soạn và chỉnh tài liệu trong `docs/`, vẽ sơ đồ draw.io, [bổ sung: tokenizer/test nếu có dùng AI].
- Cam kết: nhóm hiểu và giải trình được toàn bộ cấu hình và code.

## Khó khăn
- GSI `NoteIdIndex` phải tạo lại với projection `KEYS_ONLY` (lúc 02:35, 11-12-2026) để giảm dung lượng lưu trữ.
- [bổ sung khó khăn thật khác nếu có]

## Kế hoạch tuần 2
- Cài đặt CRUD API (Lambda + API Gateway).
- Tích hợp S3 và DynamoDB, presigned URL cho tệp đính kèm.
- Lambda `indexer` và Inverted Index cơ bản, tính TF-IDF.
