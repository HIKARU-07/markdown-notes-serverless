# System Architecture

## 1. Project Overview

Đề tài của nhóm em là xây dựng ứng dụng ghi chú trực tuyến bằng Markdown (Markdown Notes Application).

Theo yêu cầu của đề bài, ứng dụng cần có các chức năng chính:
- Tạo, xem, chỉnh sửa và xóa ghi chú (CRUD).
- Lưu nội dung Markdown và file đính kèm trên Amazon S3.
- Xây dựng Inverted Index bằng AWS Lambda và lưu dữ liệu vào DynamoDB.
- Cung cấp chức năng tìm kiếm ghi chú bằng TF-IDF.
- Xây dựng giao diện web để người dùng sử dụng ứng dụng.

Đề bài yêu cầu nhóm tự xây dựng cơ chế tìm kiếm toàn văn và không được sử dụng OpenSearch.

## 2. AWS Services

| Dịch vụ | Vai trò trong dự án | Trạng thái (cuối tuần 1) |
|---|---|---|
| Amazon S3 | Lưu nội dung Markdown và file đính kèm. | Đã tạo |
| Amazon DynamoDB | Lưu thông tin ghi chú và Inverted Index. | Đã tạo 2 bảng |
| AWS Lambda | Xử lý chức năng của ứng dụng và xây dựng Inverted Index. | Dự kiến làm ở tuần 2 |
| Amazon API Gateway | Tiếp nhận các yêu cầu từ giao diện web. | Dự kiến làm ở tuần 2 |
| Amazon CloudWatch | Xem log và kiểm tra lỗi. | Dự kiến dùng từ tuần 2-3 |

Nhóm sử dụng IAM LabRole được cung cấp trong AWS Learner Lab để cấp quyền truy cập các dịch vụ.

## 3. Foundation Setup (Week 1)

Trong tuần 1, nhóm đã hoàn thành các công việc chuẩn bị nền tảng sau.

## 3. Foundation Setup (Week 1)

Trong tuần 1, nhóm đã hoàn thành các công việc chuẩn bị nền tảng sau.

| Hạng mục | Kết quả thực hiện | Minh chứng |
|---|---|---|
| Learner Lab | Đã khởi động lab, ngân sách sử dụng 0/50 USD. | [Learner Lab](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/01-learner-lab.png) |
| IAM | Dùng `LabRole` có sẵn, không tạo IAM user/role mới. | [IAM LabRole](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/03-iam-labrole.png) |
| S3 | Đã tạo bucket `markdown-notes-serverless-25110197`, bật Block Public Access (4/4), mã hóa mặc định SSE-S3. | [S3 bucket](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/04-s3-bucket.png), [CLI kiểm tra S3](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/09-cli-identity-s3-security.png) |
| DynamoDB | Đã tạo bảng `MarkdownNotes` và `MarkdownInvertedIndex`, chế độ on-demand. | [Bảng MarkdownNotes](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/05-dynamodb-notes.png), [Bảng MarkdownInvertedIndex](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/06-dynamodb-index.png), [GSI NoteIdIndex](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/10-gsi-noteidindex.png) |
| Tags | Gắn `Project = MarkdownNotes`, `Owner = 25110197` cho S3 và hai bảng DynamoDB. | [Tag S3](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/07a-tags-s3.png), [Tag MarkdownNotes](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/07b-tags-dynamodb-notes.png), [Tag MarkdownInvertedIndex](https://github.com/HIKARU-07/markdown-notes-serverless/blob/main/evidence/image/07c-tags-dynamodb-index.png) |

Về VPC: kiến trúc của nhóm là serverless nên không cần tạo VPC riêng và không đặt Lambda trong VPC. Lambda chỉ gọi S3 và DynamoDB qua endpoint công khai của AWS; nếu đặt Lambda trong VPC thì phải thêm NAT Gateway hoặc VPC endpoint, làm tăng chi phí và độ phức tạp mà không cần thiết cho đề tài này.


## 4. Architecture Diagram

Sơ đồ nền tảng đã triển khai trong tuần 1:

![Kiến trúc tuần 1](../evidence/image/08-architecture.png)
*Hình 1. Các tài nguyên AWS đã tạo trong tuần 1.*

**Giải thích:**
- Sinh viên đăng nhập Learner Lab và sử dụng IAM LabRole để thao tác với các dịch vụ.
- Bucket S3 `markdown-notes-serverless-25110197` dùng để lưu file `.md` và file đính kèm.
- `MarkdownNotes` lưu thông tin ghi chú; `MarkdownInvertedIndex` lưu dữ liệu phục vụ tìm kiếm.

### Kiến trúc dự kiến cho các tuần sau

```text
Trình duyệt -> API Gateway -> Lambda notes-api  -> S3 (ghi/đọc .md)
                                                 -> DynamoDB MarkdownNotes
                           -> Lambda search-api -> DynamoDB MarkdownInvertedIndex

S3 (sự kiện khi lưu file .md) -> Lambda indexer -> DynamoDB MarkdownInvertedIndex
```

Phần này là thiết kế, sẽ được triển khai ở tuần 2-3 và có thể điều chỉnh.

## 5. Create Note Flow (dự kiến)

1. Người dùng nhập tiêu đề và nội dung ghi chú trên giao diện web.
2. Giao diện gửi yêu cầu đến API Gateway, API Gateway chuyển đến Lambda `notes-api`.
3. `notes-api` lưu nội dung Markdown vào S3 (`notes/<noteId>.md`) và lưu thông tin ghi chú vào `MarkdownNotes`.
4. S3 phát sự kiện khi file `.md` được lưu (chỉ với prefix `notes/` và suffix `.md`).
5. Lambda `indexer` đọc file, tách từ, tính tần suất và ghi vào `MarkdownInvertedIndex`.

Chỉ mục được cập nhật bất đồng bộ nên kết quả tìm kiếm có thể xuất hiện chậm hơn một chút sau khi lưu.

## 6. Search Flow (dự kiến)

1. Người dùng nhập từ khóa, giao diện gửi yêu cầu đến API Gateway rồi đến Lambda `search-api`.
2. Lambda tách từ khóa, truy vấn `MarkdownInvertedIndex` theo từng `token`.
3. Lambda tính điểm TF-IDF cho các ghi chú tìm được (cách lấy `N` và `df` xem `docs/data-model.md`).
4. Kết quả được sắp xếp theo điểm giảm dần và trả về giao diện web.

## 7. AWS Region

Nhóm chỉ sử dụng `us-east-1` cho toàn bộ tài nguyên để tránh phải quản lý ở nhiều khu vực.

## 8. Security

- Sử dụng LabRole, không tạo IAM user/role mới.
- Không đưa Access Key / Secret Key lên GitHub.
- Đã bật Block Public Access cho bucket dữ liệu (xem minh chứng 09).
- Bucket dữ liệu mã hóa mặc định SSE-S3; bảng DynamoDB mã hóa bằng AWS-owned key.

## 9. Frontend Hosting

Nhóm chưa quyết định cách đặt giao diện web. Nếu dùng S3 static website thì phải dùng một bucket riêng, vì bucket dữ liệu cần giữ Block Public Access. Quyết định sẽ được chốt ở tuần 2.

## 10. Monitoring

Từ tuần 2-3, nhóm dùng CloudWatch Logs để kiểm tra log Lambda và tìm nguyên nhân lỗi khi xử lý yêu cầu.

## 11. Future Development

- **Phase 2:** Semantic Search bằng Embeddings và pgvector.
- **Phase 3:** Real-time Collaboration và Access Control.
