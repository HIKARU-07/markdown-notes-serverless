# API Specification

## 1. Introduction

Trong tài liệu này, em mô tả các API của Markdown Notes Application: tạo, xem, cập nhật, xóa, tìm kiếm ghi chú và tải tệp đính kèm. API được em triển khai ở tuần 2 và kiểm thử trên AWS thật (minh chứng ở `evidence/week2/`). Các thay đổi của tuần 3 được em kiểm thử trên máy bằng moto; ngày 23/12, smoke test trên môi trường thử `-iac` ở AWS thật đạt 30/30.

- Amazon API Gateway (HTTP API): tiếp nhận HTTP request, đẩy nguyên request vào Lambda theo kiểu proxy integration (payload format 2.0, event có `routeKey`).
- AWS Lambda: `notes-api` (9 route), `search-api` (1 route).
- Amazon DynamoDB: lưu thông tin ghi chú (`MarkdownNotes`) và chỉ mục tìm kiếm (`MarkdownInvertedIndex`).
- Amazon S3: lưu nội dung Markdown và tệp đính kèm.

## 2. API Base URL

```text
https://{api-id}.execute-api.us-east-1.amazonaws.com
```

`{api-id}` là mã của HTTP API `markdown-notes-api`, lấy bằng lệnh `aws apigatewayv2 get-apis`. API dùng stage `$default` (auto-deploy) nên URL không có tên stage. CORS đã bật ở mức API, chỉ cho phép origin của trang web và `http://localhost:8080` (chạy thử). Stage giới hạn 10 request/giây, burst 20; vượt giới hạn trả `429`.

## 3. Notes API

Mọi route có `{noteId}` (kể cả tệp đính kèm) bắt buộc có `?userId=`. Ghi chú không tồn tại trả `404`, thiếu `userId` trả `400`, `userId` không phải chủ ghi chú trả `403`.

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
2. Lưu thông tin ghi chú vào `MarkdownNotes` và tăng `totalNotes` trong cùng một giao dịch DynamoDB.
3. Lưu nội dung Markdown vào S3 (`notes/<noteId>.md`) sau. Nếu ghi S3 lỗi thì hoàn tác giao dịch ở bước 2.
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

- Method: GET - Endpoint: `/notes/{noteId}?userId=user001`
- Status: `200 OK`, `400` thiếu `userId`, `403` sai chủ, `404` không tồn tại.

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

- Method: PUT - Endpoint: `/notes/{noteId}?userId=user001`
- Status: `200 OK`, `400` thiếu `userId` hoặc dữ liệu sai kiểu, quá dài, `403` sai chủ, `404` không tồn tại.

**Request Body** (`title`, `content`, `tags` đều tùy chọn, trường nào không gửi thì giữ nguyên; `tags` là danh sách, chỉ giữ tối đa 10 thẻ):

```json
{
  "title": "Introduction to AWS Lambda",
  "content": "Updated content about AWS Lambda.",
  "tags": ["aws", "lambda"]
}
```

**Response:**

```json
{
  "message": "Note updated successfully",
  "noteId": "note-47a8ab658454"
}
```

**Processing:** cập nhật `title`, `tags` và `updatedAt` trong `MarkdownNotes`, sau đó luôn ghi lại file `.md` trên S3 (kể cả khi chỉ đổi tiêu đề) để S3 kích hoạt `indexer`. `indexer` dùng GSI `NoteIdIndex` để xóa các token cũ rồi ghi token mới.

### 3.5. Delete Note

- Method: DELETE - Endpoint: `/notes/{noteId}?userId=user001`
- Status: `204 No Content` (không có body), `400` thiếu `userId`, `403` sai chủ, `404` không tồn tại.

**Processing:** `notes-api` xóa trực tiếp, không qua sự kiện S3: xóa bản ghi trong `MarkdownNotes` và giảm `totalNotes` trong cùng một giao dịch (hai yêu cầu xóa đồng thời chỉ trừ một lần), xóa các token của ghi chú trong `MarkdownInvertedIndex` (tìm bằng GSI `NoteIdIndex`), xóa file `notes/<noteId>.md` và các tệp trong `attachments/<noteId>/`. Bản ghi được xóa trước để `indexer` (nếu còn sự kiện treo) không dựng lại chỉ mục.

## 4. Attachments API

Ở phần tệp đính kèm, em không để Lambda nhận tệp. Lambda ký sẵn một presigned URL (bằng quyền LabRole) cho đúng một tệp, client gửi tệp thẳng lên S3. Cách này tránh giới hạn kích thước payload của API Gateway (10 MB) và Lambda (6 MB), bucket vẫn giữ Block Public Access.

### 4.1. Request Upload URL

- Method: POST - Endpoint: `/notes/{noteId}/attachments?userId=user001`
- Status: `200 OK`, `400` thiếu `userId` hoặc `fileName`/`size` không hợp lệ, `403` sai chủ, `404` ghi chú không tồn tại.

**Request Body:**

```json
{
  "fileName": "hello.txt",
  "contentType": "text/plain",
  "size": 9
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
- `size` bắt buộc, là số nguyên byte từ 1 đến 10.485.760 (10 MB).
- Client dùng `PUT` gửi tệp tới `uploadUrl` trong vòng 300 giây. `Content-Type` và dung lượng tệp phải đúng như đã khai báo vì được ký vào URL, nếu khác thì S3 trả `403`.

### 4.2. List Attachments

- Method: GET - Endpoint: `/notes/{noteId}/attachments?userId=user001`
- Status: `200 OK`, `400`, `403`, `404`.

```json
{
  "attachments": [
    { "fileName": "hello.txt", "size": 9, "lastModified": "2026-12-22T08:00:00Z" }
  ]
}
```

### 4.3. Get Download URL

- Method: GET - Endpoint: `/notes/{noteId}/attachments/{fileName}?userId=user001`
- Status: `200 OK`, `400` thiếu `userId` hoặc `fileName` không hợp lệ, `403` sai chủ, `404` ghi chú hoặc tệp không tồn tại.

```json
{
  "downloadUrl": "https://<bucket>.s3.amazonaws.com/attachments/note-47a8ab658454/hello.txt?X-Amz-...",
  "expiresIn": 300
}
```

URL tải về ép `Content-Disposition: attachment` nên trình duyệt tải tệp xuống, không mở trực tiếp.

### 4.4. Delete Attachment

- Method: DELETE - Endpoint: `/notes/{noteId}/attachments/{fileName}?userId=user001`
- Status: `204 No Content`, `400`, `403`, `404`.

## 5. Search API

### 5.1. Search Notes

- Method: GET - Endpoint: `/search?q=lambda&userId=user001`
- Status: `200 OK`, hoặc `400` nếu thiếu `q` hoặc `userId`, `q` dài hơn 200 ký tự, hoặc tách ra quá 30 token khác nhau (tính cả bigram).
- `q` chỉ gồm ký hiệu (ví dụ `!!!`) trả `200` với `results` rỗng.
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

1. Chuẩn hóa nội dung (Unicode NFC, chữ thường; bỏ URL, đường dẫn của link Markdown, thẻ HTML và từ dài quá 64 ký tự), tách từ và tạo bigram để hỗ trợ tiếng Việt. Tiêu đề cũng được lập chỉ mục cùng nội dung.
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
| 403 | Forbidden - không phải chủ ghi chú |
| 404 | Not Found - không tìm thấy ghi chú, tệp đính kèm hoặc route |
| 429 | Too Many Requests - vượt giới hạn tốc độ của stage (do API Gateway trả) |
| 500 | Internal Server Error - lỗi bất ngờ, chi tiết ở CloudWatch Logs |

Mọi lỗi trả về dạng `{"message": "..."}`.

## 8. Notes

- Em chưa làm xác thực người dùng vì chưa nằm trong phạm vi giai đoạn 1; `userId` do client tự gửi. Kiểm tra chủ ghi chú chặn truy cập chéo do nhầm lẫn hoặc đoán `noteId`, nhưng ai biết `userId` của người khác vẫn mạo danh được.
- Chỉ mục được cập nhật bất đồng bộ nên tìm kiếm ngay sau khi tạo hoặc sửa có thể cần đợi vài giây.
- Phần sai khác so với thiết kế tuần 1 được liệt kê ở mục "Điểm khác thiết kế tuần 1" trong `docs/architecture.md`.

