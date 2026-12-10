
# System Architecture

## 1. Project Overview

Markdown Notes Application là ứng dụng ghi chú trực tuyến cho phép người dùng tạo, chỉnh sửa, xóa và tìm kiếm nội dung Markdown.

Hệ thống được xây dựng theo mô hình Serverless trên AWS.

## 2. AWS Services

| Service | Responsibility |
|---|---|
| Amazon API Gateway | Tiếp nhận HTTP requests |
| AWS Lambda | Xử lý logic nghiệp vụ |
| Amazon DynamoDB | Lưu metadata và Inverted Index |
| Amazon S3 | Lưu Markdown và attachments |
| Amazon CloudWatch | Theo dõi log và lỗi |
| IAM LabRole | Cấp quyền cho Lambda |
## 3. Foundation Setup (Week 1)

- **VPC:** Sử dụng VPC mặc định của Learner Lab; không tạo VPC riêng vì Lambda không cần truy cập tài nguyên trong VPC (không dùng RDS/private subnet).
- **IAM:** Sử dụng LabRole có sẵn, không tạo IAM User/Role mới.
- **S3:** Tạo bucket `[tên-bucket]`, bật Block Public Access, region us-east-1.
- **DynamoDB:** Tạo 2 bảng (xem docs/data-model.md).
- **Resource Tags:** Project=MarkdownNotes, Owner=25110197 áp dụng cho S3, DynamoDB.
## 4. Architecture Diagram

```text
             USER
               |
               v
         WEB CLIENT
               |
               v
       AMAZON API GATEWAY
               |
               v
          AWS LAMBDA
          /        \
         v          v
    AMAZON S3    DYNAMODB
                     |
                     v
              INVERTED INDEX

        AMAZON CLOUDWATCH
          (MONITORING)
```

## 5. Create Note Flow

1. Người dùng nhập tiêu đề và nội dung Markdown.
2. Frontend gửi POST request đến API Gateway.
3. API Gateway gọi Lambda.
4. Lambda lưu nội dung Markdown vào S3.
5. Lambda lưu metadata vào DynamoDB.
6. Lambda xây dựng Inverted Index.
7. Chỉ mục được lưu vào DynamoDB.

## 6. Search Flow

1. Người dùng nhập từ khóa tìm kiếm.
2. Frontend gửi GET request đến API Gateway.
3. Lambda nhận từ khóa.
4. Lambda tra cứu Inverted Index trong DynamoDB.
5. Lambda tính điểm TF-IDF.
6. Kết quả được sắp xếp theo mức độ liên quan.
7. API trả kết quả về frontend.

## 7. AWS Region

Region dự kiến:

- us-east-1 (US East - N. Virginia)

Tất cả tài nguyên dự án sẽ được triển khai thống nhất trong Region này.

## 8. Security

- Sử dụng IAM LabRole theo quy định Learner Lab.
- Không sử dụng IAM User hoặc tự tạo IAM Role.
- S3 Bucket bật Block Public Access.
- Không công khai AWS credentials.
- Chỉ cấp quyền cần thiết cho Lambda.

## 9. Monitoring

Amazon CloudWatch được sử dụng để:
- Theo dõi Lambda logs.
- Kiểm tra lỗi khi xử lý API.
- Hỗ trợ debug và kiểm thử.

## 10. Future Development

- Phase 2: Semantic Search với Embeddings và pgvector.
- Phase 3: Real-time Collaboration và Access Control.
