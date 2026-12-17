# System Architecture
 
## 1. Project Overview
 
Đề tài của nhóm em là xây dựng ứng dụng ghi chú trực tuyến bằng Markdown (Markdown Notes Application).
 
Theo yêu cầu của đề bài, ứng dụng cần có các chức năng chính:
- Tạo, xem, chỉnh sửa và xóa ghi chú (CRUD).
- Lưu nội dung Markdown và file đính kèm trên Amazon S3.
- Xây dựng Inverted Index bằng AWS Lambda và lưu dữ liệu vào DynamoDB.
- Cung cấp chức năng tìm kiếm ghi chú bằng TF-IDF.
- Xây dựng giao diện web để người dùng sử dụng ứng dụng.
 
Đề bài yêu cầu nhóm tự xây dựng cơ chế tìm kiếm toàn văn và không được sử dụng OpenSearch.
 
## 2. AWS Services
 
| Dịch vụ | Vai trò trong dự án | Trạng thái (cuối tuần 2) |
|---|---|---|
| Amazon S3 | Lưu nội dung Markdown và file đính kèm; gọi `indexer` khi lưu file `.md`. | Đã tạo (tuần 1), thêm trigger và CORS (tuần 2) |
| Amazon DynamoDB | Lưu thông tin ghi chú và Inverted Index. | Đã tạo 2 bảng (tuần 1) |
| AWS Lambda | `notes-api`, `search-api`, `indexer`. | Đã tạo 3 hàm (tuần 2) |
| Amazon API Gateway | HTTP API `markdown-notes-api`, 8 route, stage `$default`, CORS. | Đã tạo (tuần 2) |
| Amazon CloudWatch | Xem log Lambda và kiểm tra lỗi. | Đã dùng đọc log `indexer` (tuần 2); dashboard và alarm dự kiến tuần 3 |
 
Nhóm sử dụng IAM LabRole được cung cấp trong AWS Learner Lab để cấp quyền truy cập các dịch vụ.
 
## 3. Foundation Setup (Week 1)
 
Trong tuần 1, nhóm đã hoàn thành các công việc chuẩn bị nền tảng sau.
 
| Hạng mục | Kết quả thực hiện | Minh chứng |
|---|---|---|
| Learner Lab | Đã khởi động lab, ngân sách sử dụng 0/50 USD. | [Learner Lab](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/01-learner-lab.png) |
| IAM | Dùng `LabRole` có sẵn, không tạo IAM user/role mới. | [IAM LabRole](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/03-iam-labrole.png) |
| S3 | Đã tạo bucket `markdown-notes-serverless-25110197`, bật Block Public Access (4/4), mã hóa mặc định SSE-S3. | [S3 bucket](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/04-s3-bucket.png), [CLI kiểm tra S3](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/09-cli-identity-s3-security.png) |
| DynamoDB | Đã tạo bảng `MarkdownNotes` và `MarkdownInvertedIndex`, chế độ on-demand. | [Bảng MarkdownNotes](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/05-dynamodb-notes.png), [Bảng MarkdownInvertedIndex](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/06-dynamodb-index.png), [GSI NoteIdIndex](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/10-gsi-noteidindex.png) |
| Tags | Gắn `Project = MarkdownNotes`, `Owner = 25110197` cho S3 và hai bảng DynamoDB. | [Tag S3](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/07a-tags-s3.png), [Tag MarkdownNotes](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/07b-tags-dynamodb-notes.png), [Tag MarkdownInvertedIndex](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/07c-tags-dynamodb-index.png) |
 
Về VPC: kiến trúc của nhóm là serverless nên không cần tạo VPC riêng và không đặt Lambda trong VPC. Lambda chỉ gọi S3 và DynamoDB qua endpoint công khai của AWS; nếu đặt Lambda trong VPC thì phải thêm NAT Gateway hoặc VPC endpoint, làm tăng chi phí và độ phức tạp mà không cần thiết cho đề tài này.
 
## 4. Architecture Diagram
 
Sơ đồ nền tảng đã triển khai trong tuần 1:
 
![Kiến trúc tuần 1](../evidence/image/08-architecture.png)
Hình 1. Các tài nguyên AWS đã tạo trong tuần 1.
 
Giải thích:
- Sinh viên đăng nhập Learner Lab và sử dụng IAM LabRole để thao tác với các dịch vụ.
- Bucket S3 `markdown-notes-serverless-25110197` dùng để lưu file `.md` và file đính kèm.
- `MarkdownNotes` lưu thông tin ghi chú; `MarkdownInvertedIndex` lưu dữ liệu phục vụ tìm kiếm.
 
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
 
Nhóm chỉ sử dụng `us-east-1` cho toàn bộ tài nguyên để tránh phải quản lý ở nhiều khu vực.
 
## 9. Security
 
- Sử dụng LabRole, không tạo IAM user/role mới.
- Không đưa Access Key / Secret Key lên GitHub.
- Đã bật Block Public Access cho bucket dữ liệu (xem minh chứng 09); tệp đính kèm truy cập qua presigned URL có hạn.
- Bucket dữ liệu mã hóa mặc định SSE-S3; bảng DynamoDB mã hóa bằng AWS-owned key.
- `GET /search` bắt buộc có `userId` để không lộ ghi chú của người khác. Chưa có xác thực người dùng thật.
- CORS đang để `AllowedOrigins = *` để thử nghiệm, dự kiến siết lại ở tuần 3.
 
## 10. Frontend Hosting
 
Ở tuần 2 giao diện web chạy trên máy (`python -m http.server 8080`) và gọi API thật. Nơi đặt giao diện sẽ được chốt ở tuần 3. Nếu dùng S3 static website thì phải dùng một bucket riêng, vì bucket dữ liệu cần giữ Block Public Access, và cần kiểm tra Learner Lab có cho mở public hay không.
 
## 11. Monitoring
 
Mỗi Lambda tự ghi log vào CloudWatch Logs (`/aws/lambda/<tên hàm>`). Ở tuần 2 nhóm dùng log để kiểm tra lỗi và đọc dòng kết quả lập chỉ mục của `indexer` (`noteId`, `tokens`, `removed`). Dashboard và alarm dự kiến làm ở tuần 3.
 
## 12. Technical Decisions (Week 2)
 
1. API Gateway HTTP API (không dùng REST API): rẻ hơn, ít bước cấu hình hơn, có sẵn CORS, event gửi vào Lambda có sẵn `routeKey`. Đề không cần API key hay usage plan.
2. Triển khai bằng AWS CLI trong CloudShell qua 3 script trong `backend/deploy/` (`01_lambda.sh`, `02_s3_trigger.sh`, `03_api.sh`): chạy lại được, nằm trong Git, tuần 3 dễ chuyển thành template IaC hơn thao tác Console.
3. Frontend chạy trên máy ở tuần 2, tuần 3 mới chọn nơi đặt.
 
## 13. Differences from Week 1 Design
 
1. Công thức IDF dùng `log(1 + N / df)` thay vì `log(N / df)`.
2. Tiêu đề cũng được lập chỉ mục, không chỉ nội dung, nên `indexer` phải đọc tiêu đề từ DynamoDB.
3. Tạo ghi chú ghi DynamoDB trước, S3 sau, vì ghi S3 kích hoạt `indexer` ngay và `indexer` cần bản ghi đã có sẵn.
4. Sửa ghi chú luôn ghi lại file `.md` (kể cả khi chỉ đổi tiêu đề) để S3 kích hoạt `indexer` lập chỉ mục lại.
5. `GET /search` bắt buộc có `userId`; xóa ghi chú do `notes-api` làm trực tiếp (bản ghi, token trong chỉ mục, file `.md`, tệp đính kèm), không qua sự kiện S3.
 
## 14. Future Development
 
- Phase 2: Semantic Search bằng Embeddings và pgvector.
- Phase 3: Real-time Collaboration và Access Control.
 
