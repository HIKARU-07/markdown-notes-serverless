# API Specification

## 1. Introduction

Tài liệu mô tả các API chính của Markdown Notes Application: tạo, xem, cập nhật, xóa, tìm kiếm ghi chú và tải tệp đính kèm. Đây là thiết kế dự kiến, sẽ triển khai từ tuần 2.

- **Amazon API Gateway:** tiếp nhận HTTP Request.
- **AWS Lambda:** xử lý yêu cầu.
- **Amazon DynamoDB:** lưu thông tin ghi chú (`MarkdownNotes`) và chỉ mục tìm kiếm (`MarkdownInvertedIndex`).
- **Amazon S3:** lưu nội dung Markdown và tệp đính kèm.

## 2. API Base URL

```text
https://{api-id}.execute-api.us-east-1.amazonaws.com
```

Đây là URL mẫu, URL thực tế được cập nhật sau khi triển khai API Gateway.

## 3. Notes API

### 3.1. Create Note

- **Method:** POST — **Endpoint:** `/notes`
- **Status:** `201 Created`

**Request Body:**

```json
{
  "userId": "user001",
  "title": "AWS Lambda",
  "content": "# AWS Lambda\nAWS Lambda is a serverless service."
}
```

**Response:**

```json
{
  "message": "Note created successfully",
  "noteId": "note001"
}
```

**Processing:**
1. Nhận dữ liệu và tạo `noteId`.
2. Lưu nội dung Markdown vào S3 (`notes/<noteId>.md`).
3. Lưu thông tin ghi chú vào `MarkdownNotes`, tăng `totalNotes`.
4. Sự kiện S3 kích hoạt Lambda `indexer` để xây dựng Inverted Index (bất đồng bộ).

### 3.2. Get All Notes

- **Method:** GET — **Endpoint:** `/notes?userId=user001` — **Status:** `200 OK`
- Truy vấn bằng GSI `UserIndex`, chỉ trả thông tin cơ bản, không trả nội dung Markdown.

```json
{
  "notes": [
    { "noteId": "note001", "title": "AWS Lambda" },
    { "noteId": "note002", "title": "Amazon S3" }
  ]
}
```

### 3.3. Get Note Detail

- **Method:** GET — **Endpoint:** `/notes/{noteId}` — **Status:** `200 OK`, hoặc `404` nếu không tồn tại.

```json
{
  "noteId": "note001",
  "userId": "user001",
  "title": "AWS Lambda",
  "content": "# AWS Lambda\nAWS Lambda is a serverless service."
}
```

Nội dung Markdown được Lambda đọc từ S3.

### 3.4. Update Note

- **Method:** PUT — **Endpoint:** `/notes/{noteId}` — **Status:** `200 OK`

**Request Body:**

```json
{
  "title": "Introduction to AWS Lambda",
  "content": "# AWS Lambda\nUpdated content about AWS Lambda."
}
```

**Response:**

```json
{
  "message": "Note updated successfully",
  "noteId": "note001"
}
```

**Processing:** ghi đè file `.md` trên S3, cập nhật `MarkdownNotes`. Lambda `indexer` dùng GSI `NoteIdIndex` để xóa các token cũ rồi ghi token mới.

### 3.5. Delete Note

- **Method:** DELETE — **Endpoint:** `/notes/{noteId}`
- **Status:** `204 No Content` (không có body).

**Processing:** xóa file trên S3 và các tệp trong `attachments/<noteId>/`, xóa bản ghi trong `MarkdownNotes` (giảm `totalNotes`), xóa các bản ghi của ghi chú trong `MarkdownInvertedIndex` (tìm bằng GSI `NoteIdIndex`).

## 4. Attachments API

### 4.1. Request Upload URL

- **Method:** POST — **Endpoint:** `/notes/{noteId}/attachments` — **Status:** `200 OK`

**Request Body:**

```json
{
  "fileName": "image.png",
  "contentType": "image/png"
}
```

**Response:**

```json
{
  "uploadUrl": "https://<bucket>.s3.amazonaws.com/attachments/note001/image.png?X-Amz-...",
  "s3Key": "attachments/note001/image.png",
  "expiresIn": 300
}
```

Client dùng `PUT` gửi file trực tiếp tới `uploadUrl`. Cách này tránh giới hạn kích thước payload của API Gateway (10 MB) và Lambda (6 MB).

### 4.2. Get Download URL

- **Method:** GET — **Endpoint:** `/notes/{noteId}/attachments/{fileName}` — **Status:** `200 OK`
- Trả về presigned URL tạm thời để tải file (bucket vẫn giữ Block Public Access).

## 5. Search API

### 5.1. Search Notes

- **Method:** GET — **Endpoint:** `/search?q=Lambda&userId=user001` — **Status:** `200 OK`

```json
{
  "keyword": "Lambda",
  "results": [
    { "noteId": "note001", "title": "AWS Lambda", "score": 0.85 }
  ]
}
```

- `score`: điểm TF-IDF, kết quả sắp xếp giảm dần.

## 6. Search Algorithm

1. Chuẩn hóa nội dung (chữ thường), tách từ và tạo bigram để hỗ trợ tiếng Việt.
2. Lambda `indexer` ghi `(token, noteId, tf)` vào `MarkdownInvertedIndex`.
3. Khi tìm kiếm, tách từ khóa và `Query` theo từng `token`.
4. Tính `score = tf × log(N / df)` (cách lấy `N`, `df` xem `docs/data-model.md`).
5. Sắp xếp và trả kết quả.

## 7. Error Handling

| Status Code | Meaning |
|---|---|
| 200 | OK |
| 201 | Created — tạo ghi chú thành công |
| 204 | No Content — xóa thành công (không có body) |
| 400 | Bad Request — dữ liệu không hợp lệ |
| 404 | Not Found — không tìm thấy ghi chú |
| 500 | Internal Server Error |

## 8. Notes

- Đây là thiết kế API ban đầu, có thể điều chỉnh khi triển khai.
- Cơ chế xác thực người dùng chưa nằm trong phạm vi giai đoạn 1; `userId` được truyền trực tiếp.
