# Infrastructure

## 1. Overview

Thư mục chứa mô tả hạ tầng AWS và các template Infrastructure as Code (IaC).

## 2. AWS Resources

| Resource | Service | Purpose | Status |
|---|---|---|---|
| markdown-notes-serverless-25110197 | Amazon S3 | Lưu file Markdown (`notes/`) và tệp đính kèm (`attachments/`) | Đã tạo (tuần 1) |
| MarkdownNotes | DynamoDB | Lưu thông tin ghi chú (GSI `UserIndex`, projection ALL) | Đã tạo (tuần 1) |
| MarkdownInvertedIndex | DynamoDB | Lưu chỉ mục ngược cho tìm kiếm (GSI `NoteIdIndex`, KEYS_ONLY) | Đã tạo (tuần 1) |
| notes-api, search-api, indexer | AWS Lambda | notes-api: CRUD ghi chú và presigned URL đính kèm; search-api: tìm kiếm xếp hạng TF-IDF; indexer: lập chỉ mục khi lưu ghi chú | Đã tạo (tuần 2) |
| markdown-notes-api | API Gateway (HTTP API) | 8 route, stage `$default` (auto-deploy), CORS | Đã tạo (tuần 2) |
| Trigger S3 → indexer; CORS bucket | Amazon S3 | Gọi indexer khi có `notes/*.md` mới; cho phép trình duyệt PUT tệp đính kèm qua presigned URL | Đã cấu hình (tuần 2) |
| CloudWatch Logs (`/aws/lambda/*`) | Amazon CloudWatch | Log của 3 hàm Lambda, dùng để debug và giám sát | Tự tạo khi Lambda chạy (tuần 2) |

### 2.1 Lambda

| Hàm | Handler | Runtime | Bộ nhớ | Timeout |
|---|---|---|---|---|
| notes-api | `notes_api.handler` | Python 3.12 | 256 MB | 15 giây |
| search-api | `search_api.handler` | Python 3.12 | 256 MB | 15 giây |
| indexer | `indexer.handler` | Python 3.12 | 256 MB | 60 giây |

- Cả 3 hàm dùng chung một gói `build.zip` (các file `.py` ở gốc), chạy bằng **LabRole**.
- Biến môi trường: `BUCKET`, `NOTES_TABLE`, `INDEX_TABLE`.

### 2.2 HTTP API (markdown-notes-api)

- Kiểu HTTP API, proxy integration, payload format 2.0, stage `$default` bật auto-deploy.
- 2 integration, 8 route:

| Route | Lambda |
|---|---|
| `POST /notes` | notes-api |
| `GET /notes` | notes-api |
| `GET /notes/{noteId}` | notes-api |
| `PUT /notes/{noteId}` | notes-api |
| `DELETE /notes/{noteId}` | notes-api |
| `POST /notes/{noteId}/attachments` | notes-api |
| `GET /notes/{noteId}/attachments/{fileName}` | notes-api |
| `GET /search` | search-api |

- CORS bật ở mức API. Có thêm quyền `lambda:InvokeFunction` cho `apigateway.amazonaws.com` trên notes-api và search-api.

### 2.3 S3

- Trigger: sự kiện `s3:ObjectCreated:*`, bộ lọc prefix `notes/` và suffix `.md`, đích là Lambda `indexer`. Tệp đính kèm không kích hoạt indexer.
- Quyền cho S3 gọi indexer (`s3.amazonaws.com`, giới hạn bucket và `AWS:SourceAccount`) là resource policy gắn trên hàm.
- CORS của bucket cho phép PUT và GET, vì trình duyệt PUT thẳng lên S3 bằng presigned URL (hạn 300 giây). Hiện `AllowedOrigins` là `*` để thử nghiệm, sẽ siết lại ở tuần 3.
- Bucket vẫn giữ Block Public Access và mã hóa SSE-S3.

## 3. Deployment Region

us-east-1

## 4. IAM Configuration

Dùng LabRole theo quy định Learner Lab. Không tạo IAM user hoặc role mới.

## 5. IaC Tools

- Tuần 1: tạo thủ công qua Console.
- Tuần 2: triển khai bằng 3 script AWS CLI trong `backend/deploy/`:
  - `01_lambda.sh`: đóng gói và tạo/cập nhật 3 hàm Lambda (chạy lại được).
  - `02_s3_trigger.sh`: cấu hình CORS bucket, quyền và trigger S3 → indexer.
  - `03_api.sh`: tạo HTTP API, integration, 8 route, stage và quyền gọi Lambda (chỉ chạy một lần).
  - `config.sh`: biến dùng chung (`BUCKET`, `ROLE_ARN`, `ACCOUNT`...), cần `source` mỗi phiên CloudShell mới.
- Tuần 3: chuyển thành template CloudFormation hoặc SAM (nếu môi trường lab hỗ trợ).

## 6. Resource Tags

```text
Project = MarkdownNotes
Owner   = 25110197
```

## 7. Status

- Tuần 1: tạo thủ công S3 và 2 bảng DynamoDB qua Console.
- Tuần 2: triển khai 3 Lambda, trigger S3 → indexer, CORS bucket và HTTP API (8 route) bằng script AWS CLI. Đã kiểm thử đầu-cuối trên AWS: tạo, sửa (chỉ mục cập nhật lại), xóa, tìm kiếm, presigned URL tải lên/xuống, và đọc CloudWatch Logs của indexer. Minh chứng nằm ở `evidence/week2/`.
- Tuần 3 (dự kiến): giám sát CloudWatch, siết CORS, chuyển script thành IaC.
- Tuần 4 (dự kiến): kiểm thử tổng thể, tối ưu chi phí, dọn dẹp tài nguyên.
