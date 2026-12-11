# Infrastructure

## 1. Overview

Thư mục chứa mô tả hạ tầng AWS và các template Infrastructure as Code (IaC).

## 2. AWS Resources

| Resource | Service | Purpose | Status (tuần 1) |
|---|---|---|---|
| markdown-notes-serverless-25110197 | Amazon S3 | Lưu file Markdown và tệp đính kèm | Đã tạo |
| MarkdownNotes | DynamoDB | Lưu thông tin ghi chú (GSI `UserIndex`) | Đã tạo |
| MarkdownInvertedIndex | DynamoDB | Lưu chỉ mục tìm kiếm (GSI `NoteIdIndex`, KEYS_ONLY) | Đã tạo |
| notes-api, search-api, indexer | AWS Lambda | Xử lý ghi chú, tìm kiếm, xây chỉ mục | Dự kiến tuần 2 |
| API Gateway | API Gateway | Cung cấp REST/HTTP API | Dự kiến tuần 2 |

## 3. Deployment Region

us-east-1

## 4. IAM Configuration

Dùng LabRole theo quy định Learner Lab. Không tạo IAM user hoặc role mới.

## 5. IaC Tools

Dự kiến: AWS CloudFormation hoặc AWS SAM (nếu môi trường lab hỗ trợ).

## 6. Resource Tags

```text
Project = MarkdownNotes
Owner   = 25110197
```

## 7. Status

Tuần 1 tạo thủ công S3 và DynamoDB qua console. Template IaC sẽ được viết ở tuần 3.
