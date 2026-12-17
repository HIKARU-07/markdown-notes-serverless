# Week 2 - AWS Evidence

## 1. Purpose

Thư mục chứa ảnh minh chứng cho việc triển khai Lambda, S3 trigger, HTTP API và test đầu-cuối trong tuần 2.

## 2. Evidence Checklist

| No. | Evidence | Filename | Status |
|---|---|---|---|
| 1 | Danh tính và LabRole | w2-01-identity-labrole.png | Done |
| 2 | Projection của 2 GSI (UserIndex=ALL, NoteIdIndex=KEYS_ONLY) | w2-02-gsi-projection.png | Done |
| 3 | Danh sách 3 hàm Lambda (runtime, handler, timeout) | w2-03-lambda-list.png | Done |
| 4 | Cấu hình notes-api: Role LabRole, 3 biến môi trường, tag | w2-04-notes-api-config.png | Done |
| 5 | Test trực tiếp notes-api trả statusCode 200 | w2-05-lambda-invoke.png | Done |
| 6 | Trigger S3 sang indexer (prefix notes/, suffix .md) | w2-06-s3-trigger.png | Done |
| 7 | CORS của bucket (PUT, GET) | w2-07-s3-cors.png | Done |
| 8 | 8 route của HTTP API | w2-08-api-routes.png | Done |
| 9 | Stage $default (auto-deploy) và CORS của API | w2-09-api-stage-cors.png | Done |
| 10 | POST /notes trả 201 | w2-10-create-201.png | Done |
| 11 | Token và tf trong bảng MarkdownInvertedIndex | w2-11-index-items.png | Done |
| 12 | Kết quả tìm kiếm có score | w2-12-search.png | Done |
| 13 | Sau khi sửa: từ cũ biến mất, từ mới xuất hiện | w2-13-update-reindex.png | Done |
| 14 | DELETE trả 204, tìm kiếm và chỉ mục đã sạch | w2-14-delete.png | Done |
| 15 | Log CloudWatch của indexer | w2-15-cloudwatch-indexer.png | Done |
| 16 | Presigned URL: PUT trả 200, S3 có tệp | w2-16-presigned-upload.png | Done |
| 17 | pytest pass trên máy B | w2-17-pytest.png | Pending |

## 3. Screenshot Requirements

Mỗi ảnh cần thể hiện: Account ID, Region, ngày giờ (qua hàm `stamp`), lệnh đã chạy và kết quả tương ứng.



## 4. Ghi chú

- E11: token "lambda" có tf=2, tổng 24 token cho ghi chú 1 (AWS Lambda).
- E13: sau khi sửa nội dung ghi chú 1 lúc 15:06:20, từ "serverless" bị xóa khỏi chỉ mục, từ "python" được thêm vào.
- E14: ghi chú 2 (Amazon S3, note-bf074eaf4575) bị xóa lúc 15:19:10 — S3, DynamoDB và chỉ mục đều sạch.
- E15: log indexer cho thấy dòng cập nhật lúc 15:06:20 có `removed: 21` (reindex sau khi sửa).
- E16: presigned PUT trả 200, S3 có `hello.txt` (9 bytes) tại `attachments/note-47a8ab658454/`.

## 5. Hình minh chứng

### 01. Danh tính và LabRole
![w2-01](../image/w2-01-identity-labrole.png)

### 02. Projection GSI
![w2-02](../image/w2-02-gsi-projection.png)

### 03. Danh sách Lambda
![w2-03](../image/w2-03-lambda-list.png)

### 04. Cấu hình notes-api
![w2-04](../image/w2-04-notes-api-config.png)

### 05. Test trực tiếp Lambda
![w2-05](../image/w2-05-lambda-invoke.png)

### 06. Trigger S3
![w2-06](../image/w2-06-s3-trigger.png)

### 07. CORS bucket
![w2-07](../image/w2-07-s3-cors.png)

### 08. Route API
![w2-08](../image/w2-08-api-routes.png)

### 09. Stage và CORS API
![w2-09](../image/w2-09-api-stage-cors.png)

### 10. Tạo ghi chú (201)
![w2-10](../image/w2-10-create-201.png)

### 11. Chỉ mục ngược
![w2-11](../image/w2-11-index-items.png)

### 12. Tìm kiếm
![w2-12](../image/w2-12-search.png)

### 13. Cập nhật và reindex
![w2-13](../image/w2-13-update-reindex.png)

### 14. Xóa ghi chú
![w2-14](../image/w2-14-delete.png)

### 15. CloudWatch Logs
![w2-15](../image/w2-15-cloudwatch-indexer.png)

### 16. Presigned URL upload
![w2-16](../image/w2-16-presigned-upload.png)

### 17. Pytest Pass
![w2-17](../image/w2-17-pytest.png)
