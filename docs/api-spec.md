# API Specification
 
## 1. Introduction
 
Tài liệu mô tả các API của Markdown Notes Application: tạo, xem, cập nhật, xóa, tìm kiếm ghi chú và tải tệp đính kèm. API đã được triển khai ở tuần 2 và kiểm thử trên AWS thật (minh chứng ở `evidence/week2/`).
 
- Amazon API Gateway (HTTP API): tiếp nhận HTTP request, đẩy nguyên request vào Lambda theo kiểu proxy integration (payload format 2.0, event có `routeKey`).
- AWS Lambda: `notes-api` (7 route), `search-api` (1 route).
- Amazon DynamoDB: lưu thông tin ghi chú (`MarkdownNotes`) và chỉ mục tìm kiếm (`MarkdownInvertedIndex`).
- Amazon S3: lưu nội dung Markdown và tệp đính kèm.
 
## 2. API Base URL
 
```text
https://{api-id}.execute-api.us-east-1.amazonaws.com
```
 
`{api-id}` là mã của HTTP API `markdown-notes-api`, lấy bằng lệnh `aws apigatewayv2 get-apis`. API dùng stage `$default` (auto-deploy) nên URL không có tên stage. CORS đã bật ở mức API.
 
## 3. Notes API
 
### 3.1. Create Note
 
- Method: POST - Endpoint:`/notes`
- Status: `201 Created`, hoặc `400` nếu thiếu `userId`, `title`, `content` hoặc dữ liệu quá dài (tiêu đề tối đa 200 ký tự, nội dung tối đa 200.000 ký tự).
 
**Request Body:**
 
```json
{
  "userId": "user001",
  "title": "AWS Lambda",
  "content": "Lambda la dich vu serverless chay ma khi co su kien",
  "tags": ["aws"]
}
```
 
`tags` là tùy chọn (danh sách, tối đa 10 thẻ).
 
**Response:**
 
```json
{
  "message": "Note created successfully",
  "noteId": "note-47a8ab658454"
}
```
 
**Processing:**
1. Nhận dữ liệu và tạo `noteId` (dạng `note-<12 ký tự hex>`).
2. Lưu thông tin ghi chú vào `MarkdownNotes` trước và tăng `totalNotes`.
3. Lưu nội dung Markdown vào S3 (`notes/<noteId>.md`) sau.
4. Sự kiện S3 kích hoạt Lambda `indexer` để xây dựng Inverted Index (bất đồng bộ).
 
Thứ tự DynamoDB trước, S3 sau là có chủ ý: ghi S3 kích hoạt `indexer` ngay, mà `indexer` cần đọc tiêu đề từ DynamoDB nên bản ghi phải có sẵn.
 
### 3.2. Get All Notes
 
- Method: GET - Endpoint: `/notes?userId=user001`
- Status: `200 OK`, hoặc `400` nếu thiếu `userId`.
- Truy vấn bằng GSI `UserIndex`, chỉ trả thông tin cơ bản, không trả nội dung Markdown. Sắp xếp theo `updatedAt` giảm dần (mới nhất trước).
 
```json
{
  "notes": [
    { "noteId": "note-47a8ab658454", "title": "AWS Lambda", "updatedAt": "2026-12-17T15:06:20Z" }
  ]
}
```
 
### 3.3. Get Note Detail
 
- Method: GET - Endpoint:`/notes/{noteId}`
- Status: `200 OK`, hoặc `404` nếu không tồn tại.
 
```json
{
  "noteId": "note-47a8ab658454",
  "userId": "user001",
  "title": "AWS Lambda",
  "tags": [],
  "updatedAt": "2026-12-17T15:06:20Z",
  "content": "Bay gio noi ve python"
}
```
 
Nội dung Markdown được Lambda đọc từ S3.
 
### 3.4. Update Note
 
- Method: PUT - **Endpoint:** `/notes/{noteId}`
- Status: `200 OK`, `404` nếu không tồn tại, `400` nếu dữ liệu không hợp lệ.
 
**Request Body** (cả hai trường đều tùy chọn, trường nào không gửi thì giữ nguyên):
 
```json
{
  "title": "Introduction to AWS Lambda",
  "content": "Updated content about AWS Lambda."
}
```
 
**Response:**
 
```json
{
  "message": "Note updated successfully",
  "noteId": "note-47a8ab658454"
}
```
 
**Processing:** cập nhật `title` và `updatedAt` trong `MarkdownNotes`, sau đó luôn ghi lại file `.md` trên S3 (kể cả khi chỉ đổi tiêu đề) để S3 kích hoạt `indexer`. `indexer` dùng GSI `NoteIdIndex` để xóa các token cũ rồi ghi token mới.
 
### 3.5. Delete Note
 
- Method: DELETE - Endpoint: `/notes/{noteId}`
- Status: `204 No Content` (không có body), hoặc `404` nếu không tồn tại.
 
**Processing:** `notes-api` xóa trực tiếp, không qua sự kiện S3: xóa bản ghi trong `MarkdownNotes` (giảm `totalNotes`), xóa các token của ghi chú trong `MarkdownInvertedIndex` (tìm bằng GSI `NoteIdIndex`), xóa file `notes/<noteId>.md` và các tệp trong `attachments/<noteId>/`. Bản ghi được xóa trước để `indexer` (nếu còn sự kiện treo) không dựng lại chỉ mục.
 
## 4. Attachments API
 
Lambda không nhận tệp. Lambda ký sẵn một presigned URL (bằng quyền LabRole) cho đúng một tệp, client gửi tệp thẳng lên S3. Cách này tránh giới hạn kích thước payload của API Gateway (10 MB) và Lambda (6 MB), bucket vẫn giữ Block Public Access.
 
### 4.1. Request Upload URL
 
- Method: POST - Endpoint: `/notes/{noteId}/attachments`
- Status: `200 OK`, `404` nếu ghi chú không tồn tại, `400` nếu `fileName` không hợp lệ.
 
**Request Body:**
 
```json
{
  "fileName": "hello.txt",
  "contentType": "text/plain"
}
```
 
**Response:**
 
```json
{
  "uploadUrl": "https://<bucket>.s3.amazonaws.com/attachments/note-47a8ab658454/hello.txt?X-Amz-...",
  "s3Key": "attachments/note-47a8ab658454/hello.txt",
  "expiresIn": 300
}
```
 
Quy tắc:
- `fileName` chỉ gồm chữ, số, dấu chấm, gạch ngang, gạch dưới, khoảng trắng, tối đa 100 ký tự và không bắt đầu bằng dấu chấm. Tên như `../etc/passwd` bị từ chối với mã 400.
- Client dùng `PUT` gửi tệp tới `uploadUrl` trong vòng 300 giây. Header `Content-Type` khi PUT phải trùng `contentType` đã ký, nếu không S3 trả `SignatureDoesNotMatch` (403).
 
### 4.2. Get Download URL
 
- Method: GET - Endpoint: `/notes/{noteId}/attachments/{fileName}`
- Status: `200 OK`, `404` nếu tệp không tồn tại, `400` nếu `fileName` không hợp lệ.
 
```json
{
  "downloadUrl": "https://<bucket>.s3.amazonaws.com/attachments/note-47a8ab658454/hello.txt?X-Amz-...",
  "expiresIn": 300
}
```
 
## 5. Search API
 
### 5.1. Search Notes
 
- Method: GET - Endpoint: `/search?q=lambda&userId=user001`
- Status: `200 OK`, hoặc `400` nếu thiếu `q` hoặc `userId`.
- `userId` là bắt buộc để không lộ ghi chú của người dùng khác. Kết quả chỉ gồm ghi chú của `userId` đó, tối đa 20 kết quả.
 
```json
{
  "keyword": "lambda",
  "results": [
    { "noteId": "note-47a8ab658454", "title": "AWS Lambda", "score": 1.3863 }
  ]
}
```
 
- `score`: điểm TF-IDF (làm tròn 4 chữ số), kết quả sắp xếp giảm dần.
 
## 6. Search Algorithm
 
1. Chuẩn hóa nội dung (chữ thường), tách từ và tạo bigram để hỗ trợ tiếng Việt. Tiêu đề cũng được lập chỉ mục cùng nội dung.
2. Lambda `indexer` ghi `(token, noteId, tf)` vào `MarkdownInvertedIndex`.
3. Khi tìm kiếm, từ khóa được tách bằng cùng bộ tách từ (từ đơn và bigram) và `Query` theo từng `token`.
4. Tính `score = tf × log(1 + N / df)` (cách lấy `N`, `df` xem `docs/data-model.md`). Công thức này thay cho `log(N / df)` ở thiết kế tuần 1 vì công thức gốc cho điểm 0 khi từ có trong mọi ghi chú hoặc `N = 1`.
5. Loại các ghi chú đã xóa hoặc của người dùng khác, sắp xếp giảm dần và trả kết quả.
 
## 7. Error Handling
 
| Status Code | Meaning |
|---|---|
| 200 | OK |
| 201 | Created - tạo ghi chú thành công |
| 204 | No Content - xóa thành công (không có body) |
| 400 | Bad Request - dữ liệu không hợp lệ hoặc thiếu tham số bắt buộc |
| 404 | Not Found - không tìm thấy ghi chú, tệp đính kèm hoặc route |
| 500 | Internal Server Error - lỗi bất ngờ, chi tiết ở CloudWatch Logs |
 
Mọi lỗi trả về dạng `{"message": "..."}`.
 
## 8. Notes
 
- Cơ chế xác thực người dùng chưa nằm trong phạm vi giai đoạn 1; `userId` được truyền trực tiếp.
- Chỉ mục được cập nhật bất đồng bộ nên tìm kiếm ngay sau khi tạo hoặc sửa có thể cần đợi vài giây.
- Phần sai khác so với thiết kế tuần 1 được liệt kê ở mục "Điểm khác thiết kế tuần 1" trong `docs/architecture.md`.
 
