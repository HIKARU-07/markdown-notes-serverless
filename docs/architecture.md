# System Architecture
 
## 1. Project Overview
 
Đề tài của nhóm em là xây dựng ứng dụng ghi chú trực tuyến bằng Markdown (Markdown Notes Application).
 
Theo yêu cầu của đề bài, ứng dụng cần có các chức năng chính:
- Tạo, xem, chỉnh sửa và xóa ghi chú (CRUD).
- Lưu nội dung Markdown và file đính kèm trên Amazon S3.
- Xây dựng Inverted Index bằng AWS Lambda và lưu dữ liệu vào DynamoDB.
- Cung cấp chức năng tìm kiếm ghi chú bằng TF-IDF.
- Xây dựng giao diện web để người dùng sử dụng ứng dụng.
 
Đề bài yêu cầu nhóm em tự xây dựng cơ chế tìm kiếm toàn văn và không được sử dụng OpenSearch.
 
## 2. AWS Services

| Dịch vụ | Vai trò trong dự án | Tuần 3 |
|---|---|---|
| Amazon S3 | Bucket dữ liệu (`.md`, tệp đính kèm; riêng tư) và bucket website (giao diện; công khai chỉ đọc). | Tạo bằng CloudFormation |
| Amazon DynamoDB | `MarkdownNotes` và `MarkdownInvertedIndex`, on-demand. | Tạo bằng CloudFormation |
| AWS Lambda | `notes-api`, `search-api`, `indexer` (Python 3.12). | Tạo bằng CloudFormation |
| Amazon API Gateway | HTTP API, 10 route, stage `$default` có throttle 10 req/s, burst 20. | Tạo bằng CloudFormation |
| Amazon CloudWatch | Log (lưu 14 ngày), 2 metric filter, dashboard, 9 alarm. | Mới |
| AWS CloudFormation | `infra/backend.yaml`, `infra/frontend.yaml`. | Mới |
| Amazon SNS | Email cảnh báo, chỉ tạo khi đặt `AlarmEmail`. | Tùy chọn |

Nhóm em dùng IAM `LabRole` có sẵn của AWS Learner Lab, không tạo IAM role mới.

Trạng thái (25/12): nhóm em triển khai môi trường `-iac` ngày 23/12 và cutover môi trường chính ngày 24/12. Sau khi Learner Lab của 25110197 bị khóa, ngày 25/12 nhóm dựng lại từ template trên tài khoản `584024438082`, smoke test 30/30. Các tên bucket có hậu tố `25110197` ở tài liệu này là của tài khoản cũ.
 
## 3. Foundation Setup (Week 1)
 
Trong tuần 1, nhóm em đã hoàn thành các công việc chuẩn bị nền tảng sau.
 
| Hạng mục | Kết quả thực hiện | Minh chứng |
|---|---|---|
| Learner Lab | Đã khởi động lab, ngân sách sử dụng 0/50 USD. | [Learner Lab](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/01-learner-lab.png) |
| IAM | Dùng `LabRole` có sẵn, không tạo IAM user/role mới. | [IAM LabRole](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/03-iam-labrole.png) |
| S3 | Đã tạo bucket `markdown-notes-serverless-25110197`, bật Block Public Access (4/4), mã hóa mặc định SSE-S3. | [S3 bucket](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/04-s3-bucket.png), [CLI kiểm tra S3](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/09-cli-identity-s3-security.png) |
| DynamoDB | Đã tạo bảng `MarkdownNotes` và `MarkdownInvertedIndex`, chế độ on-demand. | [Bảng MarkdownNotes](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/05-dynamodb-notes.png), [Bảng MarkdownInvertedIndex](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/06-dynamodb-index.png), [GSI NoteIdIndex](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/10-gsi-noteidindex.png) |
| Tags | Gắn `Project = MarkdownNotes`, `Owner = 25110197` cho S3 và hai bảng DynamoDB. | [Tag S3](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/07a-tags-s3.png), [Tag MarkdownNotes](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/07b-tags-dynamodb-notes.png), [Tag MarkdownInvertedIndex](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/07c-tags-dynamodb-index.png) |
 
Về VPC: kiến trúc của nhóm em là serverless nên không cần tạo VPC riêng và không đặt Lambda trong VPC. Lambda chỉ gọi S3 và DynamoDB qua endpoint công khai của AWS; nếu đặt Lambda trong VPC thì phải thêm NAT Gateway hoặc VPC endpoint, làm tăng chi phí và độ phức tạp mà không cần thiết cho đề tài này.
 
## 4. Architecture Diagram
 
Sơ đồ nền tảng đã triển khai trong tuần 1:
 
![Kiến trúc tuần 1](../evidence/image/08-architecture.png)
Hình 1. Các tài nguyên AWS đã tạo trong tuần 1.
 
Giải thích:
- Sinh viên đăng nhập Learner Lab và sử dụng IAM LabRole để thao tác với các dịch vụ.
- Bucket S3 `markdown-notes-serverless-25110197` dùng để lưu file `.md` và file đính kèm.
- `MarkdownNotes` lưu thông tin ghi chú; `MarkdownInvertedIndex` lưu dữ liệu phục vụ tìm kiếm.
 
### Kiến trúc tuần 3

```text
Trình duyệt --HTTP--> S3 website (bucket web: index.html, config.js, vendor/)
Trình duyệt --HTTPS--> API Gateway --> Lambda notes-api  --> DynamoDB (2 bảng), S3 dữ liệu
                                   --> Lambda search-api --> DynamoDB (2 bảng)
S3 dữ liệu (notes/*.md được lưu) --> Lambda indexer --> DynamoDB
Trình duyệt --PUT/GET bằng presigned URL--> S3 dữ liệu (attachments/)
3 Lambda, API Gateway, DynamoDB --> CloudWatch (log, metric, dashboard, alarm)
```
### Kiến trúc cuối cùng (tuần 4)

```mermaid
flowchart LR
  U[Trình duyệt] --> W[S3 website]
  U --> G[API Gateway HTTP API]
  G --> N[Lambda notes-api]
  G --> S[Lambda search-api]
  N --> D[(DynamoDB MarkdownNotes)]
  N --> B[(S3 dữ liệu)]
  N --> I[(DynamoDB InvertedIndex)]
  S --> I
  S --> D
  B -- notes/*.md --> X[Lambda indexer]
  X --> B
  X --> D
  X --> I
  U -- presigned URL --> B
  N & S & X & G --> C[CloudWatch]
```
### Kiến trúc đã triển khai ở tuần 2
 
```text
Trình duyệt -> API Gateway (HTTP API) -> Lambda notes-api  -> DynamoDB MarkdownNotes
                                                            -> S3 (ghi/đọc .md, presigned URL)
                                      -> Lambda search-api -> DynamoDB MarkdownInvertedIndex
 
S3 (sự kiện khi lưu file notes/*.md) -> Lambda indexer -> DynamoDB MarkdownInvertedIndex
 
Trình duyệt --PUT/GET bằng presigned URL--> S3 (attachments/)
```
 
Chi tiết API Gateway:
- HTTP API với proxy integration, payload format 2.0, event gửi vào Lambda có trường `routeKey` (ví dụ `GET /notes/{noteId}`).
- 2 integration: `notes-api` (7 route) và `search-api` (1 route `GET /search`), tổng 8 route.
- Stage `$default` bật auto-deploy. CORS bật ở mức API; S3 phải bật CORS riêng vì trình duyệt PUT tệp đính kèm thẳng lên S3, không đi qua API Gateway.
 
Chi tiết quyền: Lambda chạy bằng LabRole. API Gateway và S3 là bên gọi Lambda nên mỗi hàm có thêm resource policy (`lambda add-permission`) cho `apigateway.amazonaws.com` (notes-api, search-api) và `s3.amazonaws.com` (indexer, giới hạn đúng bucket và account).
 
## 5. Create Note Flow
 
1. Người dùng nhập tiêu đề và nội dung ghi chú trên giao diện web.
2. Giao diện gửi yêu cầu đến API Gateway, API Gateway chuyển đến Lambda `notes-api`.
3. `notes-api` lưu thông tin ghi chú vào `MarkdownNotes` trước, rồi lưu nội dung Markdown vào S3 (`notes/<noteId>.md`) sau.
4. S3 phát sự kiện khi file `.md` được lưu (chỉ với prefix `notes/` và suffix `.md`, nên tệp đính kèm không kích hoạt `indexer`).
5. Lambda `indexer` đọc tiêu đề từ DynamoDB và nội dung từ S3, tách từ (từ đơn và bigram), tính tần suất và ghi vào `MarkdownInvertedIndex`. Token cũ không còn trong bản mới bị xóa.
 
Chỉ mục được cập nhật bất đồng bộ nên kết quả tìm kiếm có thể xuất hiện chậm hơn một chút sau khi lưu.
 
## 6. Search Flow
 
1. Người dùng nhập từ khóa, giao diện gửi yêu cầu `GET /search?q=...&userId=...` đến API Gateway rồi đến Lambda `search-api`. Thiếu `userId` thì trả 400.
2. Lambda tách từ khóa bằng cùng bộ tách từ với lúc lập chỉ mục, truy vấn `MarkdownInvertedIndex` theo từng `token`.
3. Lambda tính điểm TF-IDF với `idf = log(1 + N / df)` (cách lấy `N` và `df` xem `docs/data-model.md`).
4. Loại ghi chú đã xóa hoặc của người dùng khác, sắp xếp theo điểm giảm dần và trả về giao diện web.
 
## 7. Update and Delete Flow
 
- Sửa: `notes-api` cập nhật `MarkdownNotes` rồi ghi lại file `.md` (kể cả khi chỉ đổi tiêu đề) để S3 kích hoạt `indexer` lập chỉ mục lại.
- Xóa: `notes-api` làm trực tiếp, không qua sự kiện S3: xóa bản ghi, token trong chỉ mục (tìm bằng GSI `NoteIdIndex`), file `.md` và tệp đính kèm.
- Tệp đính kèm: `notes-api` ký presigned URL (hạn 300 giây) cho đúng một tệp; client PUT hoặc GET thẳng với S3.
 
## 8. AWS Region
 
Nhóm em chỉ sử dụng `us-east-1` cho toàn bộ tài nguyên để tránh phải quản lý ở nhiều khu vực.
 
## 9. Security

- Nhóm em dùng `LabRole`; không tạo IAM user/role mới, không đưa khóa truy cập lên GitHub.
- Bucket dữ liệu: Block Public Access 4/4, SSE-S3. Bucket web tách riêng, chỉ cho phép công khai `s3:GetObject`.
- CORS của API và bucket dữ liệu chỉ cho origin của trang web và `http://localhost:8080` (tham số `AllowedOrigin`, `DevOrigin`), không dùng `*`.
- Mọi route theo `noteId` bắt buộc `?userId=`: thiếu trả 400, sai chủ trả 403. `GET /notes` và `GET /search` chỉ trả ghi chú của `userId` đó.
- Tệp đính kèm: tối đa 10 MB, dung lượng được ký vào presigned URL (hạn 300 giây); tải về ép `Content-Disposition: attachment`.
- Bản xem trước Markdown được làm sạch bằng DOMPurify.
- **Hạn chế:** nhóm em chưa làm xác thực. `userId` do client tự gửi nên ai biết `userId` của người khác vẫn mạo danh được. CORS chỉ ràng buộc trình duyệt.

## 10. Frontend Hosting

Nhóm em đặt giao diện trên S3 static website, bucket riêng `markdown-notes-web-25110205[-iac]` (`infra/frontend.yaml`), địa chỉ HTTP. `infra/deploy_frontend.sh` sinh `config.js` chứa địa chỉ API rồi đồng bộ thư mục `frontend/`. Có thể chạy trên máy bằng `python -m http.server 8080`.

## 11. Monitoring

Chúng em muốn biết khi nào hệ thống lỗi, kể cả những lỗi đã được code bắt lại.

- Lambda ghi log JSON một dòng. `notes-api` và `search-api` bắt lỗi và trả 500 nên chỉ số Lambda `Errors` không tăng; metric filter đếm dòng `level=ERROR` thành `MarkdownNotes/AppErrors`. `indexer` không bắt lỗi để `Errors` tăng và sự kiện được gọi lại.
- 9 alarm: `Errors` ×3, `Duration` p95 ×3, `api-5xx`, `api-latency-p95`, `app-errors`.
- Dashboard `MarkdownNotes[-iac]`: invocations, errors, throttles, duration, lỗi ứng dụng, API Gateway, DynamoDB, thời gian theo route.

## 12. Technical Decisions (Week 3)

1. Chúng em chọn CloudFormation thuần thay vì SAM vì CloudShell có sẵn AWS CLI.
2. Tham số `NameSuffix` để dựng môi trường `-iac` song song, không đụng dữ liệu đang có.
3. Tách `frontend.yaml` khỏi `backend.yaml`: nếu bucket công khai bị chặn thì backend không bị ảnh hưởng.
4. Tạo/xóa ghi chú và cập nhật bộ đếm `totalNotes` trong cùng một giao dịch DynamoDB.
5. Giữ nguyên công thức TF-IDF, tên bảng, GSI và cấu trúc chỉ mục.

## 13. Differences from Week 2

So với tuần 2, hệ thống của nhóm em thay đổi ở các điểm sau:

1. API tăng từ 8 lên 10 route (liệt kê và xóa tệp đính kèm); route theo `noteId` cần `userId`.
2. Tokenizer chuẩn hóa Unicode NFC, bỏ URL, thẻ HTML và token dài hơn 64 ký tự.
3. `indexer` tăng từ 256 MB / 60 giây lên 512 MB / 120 giây.
4. CORS từ `*` sang origin cụ thể.
5. Triển khai bằng template thay cho 3 script trong `backend/deploy/` (giữ lại làm lịch sử).
 
## 14. Future Development
 
- Phase 2: Semantic Search bằng Embeddings và pgvector.
- Phase 3: Real-time Collaboration và Access Control.
 
