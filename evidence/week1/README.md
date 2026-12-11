# Week 1 - AWS Evidence

## 1. Purpose

Thư mục chứa ảnh minh chứng cho các tài nguyên AWS thiết lập trong tuần 1.

## 2. Evidence Checklist

| No. | Evidence | Filename | Status |
|---|---|---|---|
| 1 | Learner Lab started | 01-learner-lab.png | Done |
| 2 | AWS Region | 02-region.png | Done |
| 3 | IAM LabRole | 03-iam-labrole.png | Done |
| 4 | S3 Bucket | 04-s3-bucket.png | Done |
| 5 | DynamoDB Notes table | 05-dynamodb-notes.png | Done |
| 6 | DynamoDB Index table (bảng `MarkdownInvertedIndex`) | 06-dynamodb-index.png | Done |
| 7a | Tag S3 bucket | 07a-tags-s3.png | Done |
| 7b | Tag bảng MarkdownNotes | 07b-tags-dynamodb-notes.png | Done |
| 7c | Tag bảng MarkdownInvertedIndex | 07c-tags-dynamodb-index.png | Done |
| 8 | Architecture Diagram | 08-architecture.png | Done |
| 9 | CLI: danh tính, S3, tag, Block Public Access | 09-cli-identity-s3-security.png | Done |
| 10 | GSI NoteIdIndex (KEYS_ONLY) sau khi tạo lại | 10-gsi-noteidindex.png | Done |
| 11 | Lịch sử commit Git | 11-git-commits.png | Done |

## 3. Screenshot Requirements

Mỗi ảnh cần thể hiện: Account ID, Region, ngày giờ, tên tài nguyên và cấu hình liên quan.

## 4. Security Notes

- Không đưa mật khẩu, access key, secret key hoặc credentials tạm thời vào ảnh.
- Không bấm "AWS Details" rồi chụp màn hình có credentials.

## 5. Ghi chú

- Ảnh 06 gồm cả lệnh `describe-table` của bảng `MarkdownNotes` (chụp lúc 02:07).
- GSI `NoteIdIndex` được tạo lại lúc 02:35 (11-12-2026) với projection `KEYS_ONLY` (ảnh 10).

## 6. Hình minh chứng

### 01. Learner Lab
![01 Learner Lab](../image/01-learner-lab.png)

### 02. Region
![02 Region](../image/02-region.png)

### 03. IAM LabRole
![03 IAM LabRole](../image/03-iam-labrole.png)

### 04. S3 bucket
![04 S3 bucket](../image/04-s3-bucket.png)

### 05. DynamoDB - MarkdownNotes
![05 DynamoDB Notes](../image/05-dynamodb-notes.png)

### 06. DynamoDB - MarkdownInvertedIndex
![06 DynamoDB Index](../image/06-dynamodb-index.png)

### 07. Resource tags
![07a Tag S3](../image/07a-tags-s3.png)
![07b Tag Notes](../image/07b-tags-dynamodb-notes.png)
![07c Tag Index](../image/07c-tags-dynamodb-index.png)

### 08. Architecture diagram
![08 Architecture](../image/08-architecture.png)

### 09. CLI verification
![09 CLI](../image/09-cli-identity-s3-security.png)

### 10. GSI NoteIdIndex
![10 GSI](../image/10-gsi-noteidindex.png)

### 11. Git commits
![11 Git commits](../image/11-git-commits.png)
