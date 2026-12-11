# Data Model – Markdown Notes Application

## 1. Tổng quan

Ứng dụng cần lưu hai loại dữ liệu: nội dung ghi chú (và file đính kèm) và dữ liệu phục vụ tìm kiếm.

- **Amazon S3:** lưu nội dung ghi chú dạng Markdown (`.md`) và các file đính kèm như hình ảnh, PDF.
- **Amazon DynamoDB:** lưu thông tin ghi chú và chỉ mục từ khóa phục vụ tìm kiếm.

Nhóm không lưu toàn bộ nội dung file vào DynamoDB mà chỉ lưu đường dẫn (`s3Key`) đến file trên S3, để tránh lưu dữ liệu lớn trong bảng dùng để truy vấn.

Các tài nguyên dưới đây **đã được tạo** trong tuần 1 tại region `us-east-1`, có tag `Project = MarkdownNotes`, `Owner = 25110197`.

## 2. Amazon S3

Bucket: `markdown-notes-serverless-25110197` (minh chứng: [04](../evidence/week1/04-s3-bucket.png), [09](../evidence/week1/09-cli-identity-s3-security.png)).

Cấu trúc đường dẫn sẽ dùng:

| Đường dẫn | Chức năng |
|---|---|
| `notes/<noteId>.md` | Nội dung của từng ghi chú Markdown. |
| `attachments/<noteId>/<tên_file>` | File đính kèm của ghi chú tương ứng. |

Ví dụ ghi chú `note001` có nội dung tại `notes/note001.md`, ảnh đính kèm `image.png` nằm tại `attachments/note001/image.png`. Hai thư mục này chỉ xuất hiện khi có object đầu tiên được ghi vào.

## 3. Amazon DynamoDB

Cả hai bảng dùng chế độ on-demand (`PAY_PER_REQUEST`).

### 3.1. Bảng MarkdownNotes

Minh chứng: [05](../evidence/week1/05-dynamodb-notes.png).

| Thuộc tính | Kiểu | Vai trò |
|---|---|---|
| `noteId` | String | Partition Key, mã định danh ghi chú. |
| `userId` | String | Partition Key của GSI `UserIndex`, dùng để lấy danh sách ghi chú của một người dùng. |
| `title` | String | Tiêu đề ghi chú. |
| `s3Key` | String | Đường dẫn đến file Markdown trên S3. |
| `tags` | List of String | Các thẻ của ghi chú. |
| `updatedAt` | String | Thời gian cập nhật gần nhất (ISO 8601). |

Ví dụ một bản ghi:

```json
{
  "noteId": "note001",
  "userId": "user001",
  "title": "Introduction to AWS",
  "s3Key": "notes/note001.md",
  "tags": ["AWS", "Cloud"],
  "updatedAt": "2026-12-11T01:00:00Z"
}
```

### 3.2. Bảng MarkdownInvertedIndex

Minh chứng: [06](../evidence/week1/06-dynamodb-index.png), [10](../evidence/week1/10-gsi-noteidindex.png).

| Thuộc tính | Kiểu | Vai trò |
|---|---|---|
| `token` | String | Partition Key, từ khóa (đã chuẩn hóa chữ thường). |
| `noteId` | String | Sort Key, ghi chú có chứa từ khóa đó. |
| `tf` | Number | Số lần từ khóa xuất hiện trong ghi chú (Term Frequency). |

Ví dụ dữ liệu:

| token (PK) | noteId (SK) | tf |
|---|---|---:|
| aws | note001 | 3 |
| cloud | note001 | 2 |
| python | note002 | 5 |
| aws | note003 | 1 |

Truy vấn từ khóa `aws` chỉ cần `Query` theo `token = aws` để lấy toàn bộ ghi chú chứa từ đó.

**GSI `NoteIdIndex`** (PK `noteId`, SK `token`, projection `KEYS_ONLY`):
khi sửa hoặc xóa một ghi chú, hệ thống cần liệt kê hết các `token` của ghi chú đó để xóa chỉ mục cũ. Bảng chính được khóa theo `token` nên không thể tìm theo `noteId` nếu không có GSI này. Projection `KEYS_ONLY` vì chỉ cần biết cặp khóa để xóa, giúp giảm dung lượng và chi phí lưu trữ.

## 4. Cách tính TF-IDF

- **TF** lấy từ thuộc tính `tf` của từng bản ghi trong `MarkdownInvertedIndex`.
- **df** (số ghi chú chứa token) lấy bằng `Query` với `Select = COUNT` trên partition `token`.
- **N** (tổng số ghi chú) lưu trong một item đếm đặc biệt trong `MarkdownNotes` (`noteId = "__STATS__"`, thuộc tính `totalNotes`), cập nhật bằng `ADD` nguyên tử khi tạo hoặc xóa ghi chú. Item này không có `userId` nên không xuất hiện trong `UserIndex`.
- **Điểm:** `score = tf × log(N / df)`, cộng điểm các token của truy vấn cho mỗi ghi chú, sau đó sắp xếp giảm dần.

Phần này là thiết kế, có thể điều chỉnh khi triển khai ở tuần 2.

## 5. Tổng kết

| Dịch vụ | Vai trò |
|---|---|
| Amazon S3 | Lưu nội dung Markdown và file đính kèm. |
| Amazon DynamoDB | Lưu thông tin ghi chú và chỉ mục từ khóa. |
| AWS Lambda | Xử lý nội dung ghi chú và cập nhật chỉ mục khi có thay đổi (tuần 2). |
| Amazon API Gateway | Tiếp nhận yêu cầu và chuyển đến backend (tuần 2). |
