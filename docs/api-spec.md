# API Specification

## 1. Introduction

Tài liệu này mô tả các API chính của hệ thống Markdown Notes Application.

Hệ thống cung cấp các chức năng tạo, xem, cập nhật, xóa và tìm kiếm ghi chú Markdown.

Các dịch vụ AWS được sử dụng:

- **Amazon API Gateway:** Tiếp nhận HTTP Request từ phía người dùng.
- **AWS Lambda:** Xử lý các yêu cầu từ API.
- **Amazon DynamoDB:** Lưu thông tin ghi chú và chỉ mục tìm kiếm (Inverted Index).
- **Amazon S3:** Lưu nội dung Markdown và các tệp đính kèm.

## 2. API Base URL

```text
https://{api-id}.execute-api.us-east-1.amazonaws.com
```

Đây là URL mẫu. URL thực tế sẽ được cập nhật sau khi triển khai API Gateway trên AWS.

## 3. Notes API

Các API trong phần này được sử dụng để quản lý ghi chú.

### 3.1. Create Note

- **Method:** POST
- **Endpoint:** `/notes`
- **Description:** Tạo một ghi chú mới.

**Request Body:**

```json
{
  "userId": "user001",
  "title": "AWS Lambda",
  "content": "# AWS Lambda\nAWS Lambda is a serverless service."
}
```

**Expected Response:**

```json
{
  "message": "Note created successfully",
  "noteId": "note001"
}
```

**Processing:**

1. Nhận thông tin ghi chú từ Request.
2. Tạo ID cho ghi chú.
3. Lưu nội dung Markdown vào S3.
4. Lưu thông tin ghi chú vào DynamoDB.
5. Xây dựng Inverted Index từ nội dung ghi chú và lưu vào DynamoDB.

### 3.2. Get All Notes

- **Method:** GET
- **Endpoint:** `/notes`
- **Description:** Lấy danh sách ghi chú của người dùng.

**Request Example:**

```text
GET /notes?userId=user001
```

**Expected Response:**

```json
{
  "notes": [
    {
      "noteId": "note001",
      "title": "AWS Lambda"
    },
    {
      "noteId": "note002",
      "title": "Amazon S3"
    }
  ]
}
```

API trả về thông tin cơ bản của các ghi chú, không cần trả về toàn bộ nội dung Markdown.

### 3.3. Get Note Detail

- **Method:** GET
- **Endpoint:** `/notes/{noteId}`
- **Description:** Lấy thông tin chi tiết của một ghi chú.

**Request Example:**

```text
GET /notes/note001
```

**Expected Response:**

```json
{
  "noteId": "note001",
  "userId": "user001",
  "title": "AWS Lambda",
  "content": "# AWS Lambda\nAWS Lambda is a serverless service."
}
```

Nội dung Markdown được lấy từ S3 thông qua AWS Lambda.

### 3.4. Update Note

- **Method:** PUT
- **Endpoint:** `/notes/{noteId}`
- **Description:** Cập nhật tiêu đề và nội dung ghi chú.

**Request Body:**

```json
{
  "title": "Introduction to AWS Lambda",
  "content": "# AWS Lambda\nUpdated content about AWS Lambda."
}
```

**Expected Response:**

```json
{
  "message": "Note updated successfully",
  "noteId": "note001"
}
```

**Processing:**

1. Nhận thông tin cập nhật.
2. Cập nhật nội dung Markdown trong S3.
3. Cập nhật thông tin ghi chú trong DynamoDB.
4. Xây dựng lại Inverted Index để đảm bảo chỉ mục tìm kiếm khớp với nội dung mới.

### 3.5. Delete Note

- **Method:** DELETE
- **Endpoint:** `/notes/{noteId}`
- **Description:** Xóa một ghi chú.

**Request Example:**

```text
DELETE /notes/note001
```

**Expected Response:**

```json
{
  "message": "Note deleted successfully"
}
```

**Processing:**

1. Xóa nội dung ghi chú trong S3.
2. Xóa thông tin ghi chú trong DynamoDB.
3. Xóa các dữ liệu Inverted Index liên quan đến ghi chú.

## 4. Search API

### 4.1. Search Notes

- **Method:** GET
- **Endpoint:** `/search`
- **Description:** Tìm kiếm ghi chú dựa trên từ khóa trong nội dung Markdown.

**Request Example:**

```text
GET /search?q=Lambda&userId=user001
```

**Expected Response:**

```json
{
  "keyword": "Lambda",
  "results": [
    {
      "noteId": "note001",
      "title": "AWS Lambda",
      "score": 0.85
    }
  ]
}
```

Trong đó:

- `keyword`: Từ khóa người dùng tìm kiếm.
- `noteId`: ID của ghi chú phù hợp.
- `title`: Tiêu đề ghi chú.
- `score`: Điểm đánh giá mức độ phù hợp của ghi chú với từ khóa tìm kiếm.

Kết quả được sắp xếp theo điểm TF-IDF từ cao xuống thấp.

## 5. Search Algorithm

Hệ thống sử dụng thuật toán **Inverted Index kết hợp TF-IDF** để thực hiện tìm kiếm toàn văn.

Quy trình xử lý:

1. Nhận nội dung Markdown khi tạo hoặc cập nhật ghi chú.
2. Chuẩn hóa nội dung và tách thành các từ khóa.
3. Xây dựng Inverted Index để xác định những ghi chú chứa từng từ khóa.
4. Lưu chỉ mục tìm kiếm vào DynamoDB.
5. Khi người dùng tìm kiếm, API tra cứu các từ khóa trong Inverted Index.
6. Tính điểm TF-IDF để đánh giá mức độ liên quan của từng ghi chú.
7. Sắp xếp và trả về kết quả tìm kiếm.

AWS Lambda chịu trách nhiệm xây dựng và cập nhật chỉ mục khi ghi chú được lưu hoặc thay đổi.

## 6. Error Handling

Các mã HTTP dự kiến sử dụng:

| Status Code | Meaning |
|---|---|
| 200 | OK - Yêu cầu thành công |
| 201 | Created - Tạo ghi chú thành công |
| 204 | No Content - Xóa thành công |
| 400 | Bad Request - Dữ liệu gửi lên không hợp lệ |
| 404 | Not Found - Không tìm thấy ghi chú |
| 500 | Internal Server Error - Lỗi xử lý phía máy chủ |

## 7. Notes

- Đây là bản thiết kế API ban đầu phục vụ giai đoạn xây dựng kiến trúc hệ thống.
- Các API được thiết kế dựa trên những chức năng chính của đề bài.
- Nội dung Markdown và tệp đính kèm được lưu trữ trên Amazon S3.
- Thông tin ghi chú và Inverted Index được lưu trữ trên Amazon DynamoDB.
- Chi tiết về cấu trúc dữ liệu, cách lưu trữ tệp đính kèm và xử lý Request/Response sẽ được hoàn thiện trong quá trình triển khai.
- Cơ chế xác thực người dùng chưa nằm trong phạm vi thiết kế ban đầu.