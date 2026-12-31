# Infrastructure

Từ tuần 3, nhóm em mô tả hạ tầng bằng CloudFormation để có thể dựng lại mà không phải thao tác tay. Tất cả nằm ở region `us-east-1`, chạy bằng `LabRole`, tag `Project=MarkdownNotes`, `Owner=25110197`.

## 1. Tệp

| Tệp | Nội dung |
|---|---|
| `backend.yaml` | 2 bảng DynamoDB, bucket dữ liệu, 3 Lambda và log group, HTTP API 10 route, metric filter, 9 alarm, dashboard, SNS tùy chọn |
| `frontend.yaml` | Bucket website và bucket policy chỉ đọc |
| `deploy.sh` | Tạo bucket artifact, validate, package, deploy backend |
| `deploy_frontend.sh` | Deploy bucket web, sinh `config.js`, đồng bộ `frontend/` |
| `destroy.sh` | Làm rỗng bucket và xóa 2 stack (môi trường chính cần `CONFIRM_MAIN=yes`) |

## 2. Tên tài nguyên

`<s>` là hậu tố: rỗng cho môi trường chính, `-iac` cho môi trường thử.

| Loại | Tên |
|---|---|
| Stack | `markdown-notes-backend<s>`, `markdown-notes-frontend<s>` |
| Bucket | `markdown-notes-serverless-25110205<s>`, `markdown-notes-web-25110205<s>`, `markdown-notes-artifacts-25110205` (dùng chung) |
| Bảng | `MarkdownNotes<s>` (GSI `UserIndex`), `MarkdownInvertedIndex<s>` (GSI `NoteIdIndex`) |
| Lambda | `notes-api<s>`, `search-api<s>` (256 MB, 15 giây); `indexer<s>` (512 MB, 120 giây) |
| API, dashboard | `markdown-notes-api<s>`, `MarkdownNotes<s>` |

## 3. Route

| Route | Lambda |
|---|---|
| `POST /notes`, `GET /notes` | notes-api |
| `GET`, `PUT`, `DELETE /notes/{noteId}` | notes-api |
| `GET`, `POST /notes/{noteId}/attachments` | notes-api |
| `GET`, `DELETE /notes/{noteId}/attachments/{fileName}` | notes-api |
| `GET /search` | search-api |

## 4. Triển khai (CloudShell, thư mục gốc repo)

Chúng em deploy theo thứ tự bucket web, backend, rồi chạy lại frontend để nó lấy được địa chỉ API:

```bash
export SUFFIX=-iac
bash infra/deploy_frontend.sh      # tạo bucket web
ALLOWED_ORIGIN=http://markdown-notes-web-25110205-iac.s3-website-us-east-1.amazonaws.com bash infra/deploy.sh
bash infra/deploy_frontend.sh      # sinh config.js
```

Môi trường chính: `unset SUFFIX`, bỏ `ALLOWED_ORIGIN` (dùng mặc định), chạy 3 lệnh trên. Trước lần đầu phải xóa các tài nguyên tạo tay ở tuần 1-2 vì trùng tên; thao tác này **xóa dữ liệu cũ**.

Kiểm tra sau triển khai: `python3 scripts/smoke_test.py <ApiUrl> --origin <WebsiteUrl>`.

## 5. Trạng thái

Tiến độ của nhóm em qua các tuần:

- Tuần 1: tạo S3 và 2 bảng bằng Console.
- Tuần 2: 3 script AWS CLI trong `backend/deploy/` (đã được template thay thế).
- Tuần 3 (23/12): `-iac` triển khai thành công, smoke test 30/30, 9 alarm ở OK, đã kích hoạt `indexer-errors-iac` sang ALARM.
- Tuần 3 (24–25/12): cutover môi trường chính, dựng lại từ template trên tài khoản `584024438082`, deploy lại không thay đổi, smoke test 30/30.
- Tuần 4 (30/12): smoke test 30/30 (gồm CORS và phân quyền), benchmark 200 request không lỗi (p50 155 ms, p95 323 ms, p99 1.992 ms).
- Còn lại: quay video demo và dọn dẹp tài nguyên (Learner Lab) trước khi nộp.

