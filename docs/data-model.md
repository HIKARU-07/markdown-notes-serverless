# Data Model - Markdown Notes Application
 
## 1. Tổng quan
 
Ứng dụng lưu hai loại dữ liệu: nội dung ghi chú (và file đính kèm) và dữ liệu phục vụ tìm kiếm.
 
- Amazon S3: lưu nội dung ghi chú dạng Markdown (`.md`) và các file đính kèm như hình ảnh, PDF.
- Amazon DynamoDB: lưu thông tin ghi chú và chỉ mục từ khóa phục vụ tìm kiếm.
 
Nhóm em không lưu toàn bộ nội dung file vào DynamoDB mà chỉ lưu đường dẫn (`s3Key`) đến file trên S3, để tránh lưu dữ liệu lớn trong bảng dùng để truy vấn.
 
Các tài nguyên dưới đây đã được tạo trong tuần 1 tại region `us-east-1`, có tag `Project = MarkdownNotes`, `Owner = 25110197`. Tuần 2 đã triển khai code Lambda sử dụng các bảng này (minh chứng ở `evidence/week2/`).

Lưu ý: hậu tố `25110197` là của tài khoản Learner Lab cũ (xem [architecture.md](architecture.md)). Tài nguyên hiện dùng ở tài khoản `584024438082` có hậu tố `25110205`.
 
## 2. Amazon S3
 
Bucket: `markdown-notes-serverless-25110197` (minh chứng: [04-s3-bucket](../evidence/image/04-s3-bucket.png), [09-cli-identity-s3-security](../evidence/image/09-cli-identity-s3-security.png)).
 
| Đường dẫn | Chức năng |
|---|---|
| `notes/<noteId>.md` | Nội dung của từng ghi chú Markdown. Ghi file này sẽ kích hoạt Lambda `indexer`. |
| `attachments/<noteId>/<tên_file>` | File đính kèm của ghi chú tương ứng. Không kích hoạt `indexer`. |
 
Ví dụ ghi chú `note-47a8ab658454` có nội dung tại `notes/note-47a8ab658454.md`, tệp đính kèm `hello.txt` nằm tại `attachments/note-47a8ab658454/hello.txt`.
 
Cấu hình bổ sung ở tuần 2:
- Event notification: sự kiện `s3:ObjectCreated:*`, bộ lọc prefix `notes/` và suffix `.md`, đích là Lambda `indexer`.
- CORS: cho phép `PUT` và `GET` để trình duyệt tải tệp trực tiếp bằng presigned URL. Tuần 3 chỉ cho origin của trang web và `http://localhost:8080` (cấu hình trong `infra/backend.yaml`).
- Bucket vẫn giữ Block Public Access.
 
## 3. Amazon DynamoDB
 
Cả hai bảng dùng chế độ on-demand (`PAY_PER_REQUEST`).
 
### 3.1. Bảng MarkdownNotes
 
Minh chứng: [05-dynamodb-notes](../evidence/image/05-dynamodb-notes.png).
 
| Thuộc tính | Kiểu | Vai trò |
|---|---|---|
| `noteId` | String | Partition Key, mã định danh ghi chú (dạng `note-<12 ký tự hex>`). |
| `userId` | String | Partition Key của GSI `UserIndex`, dùng để lấy danh sách ghi chú của một người dùng. |
| `title` | String | Tiêu đề ghi chú. |
| `s3Key` | String | Đường dẫn đến file Markdown trên S3. |
| `tags` | List of String | Các thẻ của ghi chú (tối đa 10). |
| `updatedAt` | String | Thời gian cập nhật gần nhất (ISO 8601). |
 
GSI `UserIndex` (PK `userId`, projection **ALL**): code `GET /notes` cần `title` và `updatedAt` nên GSI phải chiếu đủ thuộc tính. Nếu projection là `KEYS_ONLY` thì danh sách ghi chú sẽ trả tiêu đề rỗng. Projection của GSI này đã được kiểm tra trên AWS thật ở tuần 2 (ảnh `w2-02`).
 
Item thống kê `__STATS__`: một item đặc biệt trong bảng (`noteId = "__STATS__"`, thuộc tính `totalNotes`) lưu tổng số ghi chú `N`, dùng cho công thức IDF. Item này không có `userId` nên không xuất hiện trong `UserIndex`, và code coi các `noteId` bắt đầu bằng `__` không phải là ghi chú.
 
Ví dụ một bản ghi:
 
```json
{
  "noteId": "note-47a8ab658454",
  "userId": "user001",
  "title": "AWS Lambda",
  "s3Key": "notes/note-47a8ab658454.md",
  "tags": [],
  "updatedAt": "2026-12-17T15:06:20Z"
}
```
 
### 3.2. Bảng MarkdownInvertedIndex
 
Minh chứng: [06-dynamodb-index](../evidence/image/06-dynamodb-index.png), [10-gsi-noteidindex](../evidence/image/10-gsi-noteidindex.png).
 
| Thuộc tính | Kiểu | Vai trò |
|---|---|---|
| `token` | String | Partition Key, từ khóa (đã chuẩn hóa chữ thường). |
| `noteId` | String | Sort Key, ghi chú có chứa từ khóa đó. |
| `tf` | Number | Số lần từ khóa xuất hiện trong ghi chú (Term Frequency). |
 
Cách tạo token (`tokenizer.py`):
- Chuyển chữ thường, tách từ bằng `\w+` (bỏ dấu câu, giữ nguyên chữ tiếng Việt có dấu).
- Mỗi từ đơn là một token. Ngoài ra, hai từ đứng cạnh nhau được ghép thành bigram bằng dấu gạch dưới (ví dụ `aws_lambda`) để hỗ trợ cụm từ tiếng Việt.
- Tiêu đề cũng được lập chỉ mục, nối với nội dung trước khi tách từ.
 
Ví dụ dữ liệu (ghi chú `AWS Lambda` vừa tạo, trước khi sửa):
 
| token (PK) | noteId (SK) | tf |
|---|---|---:|
| lambda | note-47a8ab658454 | 2 |
| aws_lambda | note-47a8ab658454 | 1 |
| serverless | note-47a8ab658454 | 1 |
 
Truy vấn từ khóa `lambda` chỉ cần `Query` theo `token = lambda` để lấy toàn bộ ghi chú chứa từ đó.
 
GSI `NoteIdIndex` (PK `noteId`, SK `token`, projection `KEYS_ONLY`): khi sửa hoặc xóa một ghi chú, hệ thống cần liệt kê hết các `token` của ghi chú đó để xóa chỉ mục cũ. Bảng chính được khóa theo `token` nên không thể tìm theo `noteId` nếu không có GSI này. Projection `KEYS_ONLY` vì chỉ cần biết cặp khóa để xóa, giúp giảm dung lượng và chi phí lưu trữ.
 
## 4. Cách tính TF-IDF
 
- TF lấy từ thuộc tính `tf` của từng bản ghi trong `MarkdownInvertedIndex`.
- df (số ghi chú chứa token) là số bản ghi trong partition `token`.
- N (tổng số ghi chú) lấy từ `totalNotes` của item `__STATS__`, được cập nhật bằng `ADD` nguyên tử khi tạo hoặc xóa ghi chú. Code dùng `max(N, df)` để phòng trường hợp bộ đếm bị lệch.
- IDF: `idf = log(1 + N / df)`.
- Điểm: `score = tf × idf`, cộng điểm các token của truy vấn cho mỗi ghi chú, sau đó sắp xếp giảm dần.

Giải thích sự biệt trong thiết kế tuần 1 (`log(N / df)`): khi từ xuất hiện trong mọi ghi chú (`df = N`) hoặc chỉ có 1 ghi chú (`N = 1`) thì `log(1) = 0`, mọi kết quả đều 0 điểm. Công thức `log(1 + N / df)` luôn cho điểm lớn hơn 0 nhưng từ hiếm vẫn nặng hơn từ phổ biến.
  
## 5. Tổng kết
 
| Dịch vụ | Vai trò |
|---|---|
| Amazon S3 | Lưu nội dung Markdown và file đính kèm; gọi `indexer` khi lưu file `.md`. |
| Amazon DynamoDB | Lưu thông tin ghi chú, bộ đếm `__STATS__` và chỉ mục từ khóa. |
| AWS Lambda | `notes-api` (CRUD, presigned URL), `search-api` (TF-IDF), `indexer` (lập chỉ mục). Đã triển khai ở tuần 2. |
| Amazon API Gateway | HTTP API tiếp nhận yêu cầu và chuyển đến Lambda. Đã triển khai ở tuần 2. |
 
