# Data Model

## 1. Bảng MarkdownNotes

| Attribute | Type | Vai trò | Ghi chú |
|---|---|---|---|
| noteId | String | Partition Key | UUID |
| userId | String | GSI Partition Key | dùng cho GSI "UserIndex" |
| title | String | - | |
| s3Key | String | - | đường dẫn file Markdown trên S3 |
| createdAt | String (ISO8601) | - | |
| updatedAt | String (ISO8601) | - | |
| tags | List\<String\> | - | optional |

**GSI:** UserIndex (PK: userId, SK: updatedAt) — liệt kê ghi chú theo user, sắp theo thời gian.

## 2. Bảng MarkdownInvertedIndex

| Attribute | Type | Vai trò | Ghi chú |
|---|---|---|---|
| token | String | Partition Key | từ khóa đã chuẩn hóa |
| noteId | String | Sort Key | |
| tf | Number | - | term frequency trong note |
| termFrequencyScore | Number | - | dùng để tính TF-IDF khi query |

## 3. Luồng cập nhật

1. Tạo/sửa note → Lambda tokenize nội dung → upsert vào MarkdownInvertedIndex theo từng token.
2. Xoá note → xoá toàn bộ entry MarkdownInvertedIndex có noteId tương ứng (cần query theo GSI phụ nếu có, hoặc scan — ghi rõ cách nhóm chọn).
