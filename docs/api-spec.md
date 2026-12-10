
# API Specification

## 1. Introduction

Tài liệu mô tả các API của hệ thống Markdown Notes Application.

Hệ thống sử dụng:
- Amazon API Gateway: Tiếp nhận HTTP Request.
- AWS Lambda: Xử lý nghiệp vụ.
- Amazon DynamoDB: Lưu trữ thông tin ghi chú và chỉ mục tìm kiếm.
- Amazon S3: Lưu nội dung Markdown và tệp đính kèm.

## 2. API Base URL

```text
https://{api-id}.execute-api.us-east-1.amazonaws.com
```

Đây là URL mẫu. URL thực tế sẽ được cập nhật sau khi triển khai API Gateway.

## 3. Notes API

### 3.1. Create Note

- Method: POST
- Endpoint: /notes
- Description: Tạo ghi chú mới.

Request Body:

```json
{
  "userId": "user001",
  "title": "AWS Lambda",
  "content": "# AWS Lambda\nAWS Lambda is a serverless service."
}
```

Expected Response:

```json
{
  "message": "Note created successfully",
  "noteId": "note001"
}
```

### 3.2. Get All Notes

- Method: GET
- Endpoint: /notes
- Description: Lấy danh sách ghi chú.

### 3.3. Get Note Detail

- Method: GET
- Endpoint: /notes/{noteId}
- Description: Lấy nội dung một ghi chú.

### 3.4. Update Note

- Method: PUT
- Endpoint: /notes/{noteId}
- Description: Cập nhật tiêu đề và nội dung ghi chú.

### 3.5. Delete Note

- Method: DELETE
- Endpoint: /notes/{noteId}
- Description: Xóa ghi chú và cập nhật chỉ mục tìm kiếm.

## 4. Search API

### Search Notes

- Method: GET
- Endpoint: /search?q={keyword}
- Description: Tìm kiếm ghi chú theo từ khóa.

Example:

```text
GET /search?q=Lambda
```

Expected Response:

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

## 5. Search Algorithm

Hệ thống sử dụng Inverted Index tự xây dựng.

Quy trình:
1. Nhận nội dung ghi chú.
2. Chuẩn hóa và tách từ.
3. Xây dựng danh sách từ khóa.
4. Lưu chỉ mục vào DynamoDB.
5. Khi tìm kiếm, tra cứu từ khóa.
6. Tính điểm TF-IDF.
7. Sắp xếp kết quả theo điểm giảm dần.

## 6. Error Handling

Các mã HTTP dự kiến:

| Status | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 500 | Internal Server Error |

## 7. Notes

Đây là bản thiết kế API ban đầu. Request, Response và cơ chế xác thực sẽ được hoàn thiện trong giai đoạn triển khai.
