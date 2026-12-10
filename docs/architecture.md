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

Theo yêu cầu của đề tài, nhóm em sử dụng các dịch vụ AWS sau:

| Dịch vụ | Vai trò trong dự án |
|---|---|
| Amazon API Gateway | Tiếp nhận các yêu cầu từ giao diện web. |
| AWS Lambda | Xử lý các chức năng của ứng dụng và xây dựng Inverted Index. |
| Amazon DynamoDB | Lưu thông tin ghi chú và Inverted Index. |
| Amazon S3 | Lưu nội dung Markdown và file đính kèm. |

Ngoài các dịch vụ chính trên, nhóm em sử dụng CloudWatch để xem log và kiểm tra lỗi trong quá trình thực hiện dự án. Nhóm cũng sử dụng IAM LabRole được cung cấp trong AWS Learner Lab để cấp quyền truy cập các dịch vụ cần thiết.

## 3. Foundation Setup (Week 1)

Trong tuần 1, nhóm em thực hiện các công việc chuẩn bị theo yêu cầu của đề bài trước khi bắt đầu xây dựng ứng dụng.

Các công việc chính gồm:

- **VPC:** Kiểm tra và sử dụng cấu hình VPC có sẵn trong AWS Learner Lab theo nhu cầu triển khai.
- **IAM:** Sử dụng LabRole hoặc LabInstanceProfile được cung cấp. Không tự tạo IAM User hoặc IAM Role mới.
- **S3:** Chuẩn bị Bucket để lưu nội dung Markdown và file đính kèm.
- **DynamoDB:** Chuẩn bị thiết kế dữ liệu để lưu thông tin ghi chú và dữ liệu tìm kiếm.
- **Resource Tags:** Gắn tag `Project` và `Owner` cho các tài nguyên AWS có hỗ trợ.
- **AWS Region:** Chỉ triển khai tài nguyên tại các Region được phép là `us-east-1` hoặc `us-west-2`.

Đối với phần thiết kế dữ liệu, nhóm em dự kiến sử dụng hai bảng DynamoDB là `NotesMetadata` và `InvertedIndex`. Chi tiết được trình bày trong file `docs/data-model.md`.

## 4. Architecture Diagram

Dựa trên các dịch vụ và chức năng mà đề bài yêu cầu, nhóm em thiết kế sơ đồ kiến trúc tổng quan như sau:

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
               /          \
              v            v
          AMAZON S3     DYNAMODB
                           |
                    +------+------+
                    |             |
                    v             v
              NotesMetadata  InvertedIndex

             AWS LAMBDA
                  |
                  v
              CLOUDWATCH
```

**Giải thích sơ đồ:**

- Người dùng sử dụng giao diện web để thao tác với ghi chú.
- API Gateway nhận yêu cầu từ giao diện và chuyển đến Lambda.
- Lambda xử lý yêu cầu, sau đó sử dụng S3 và DynamoDB để lưu hoặc lấy dữ liệu.
- `NotesMetadata` lưu thông tin của ghi chú, còn `InvertedIndex` lưu dữ liệu phục vụ tìm kiếm.
- CloudWatch được sử dụng để theo dõi log và kiểm tra lỗi.

Trong sơ đồ, hai bảng `NotesMetadata` và `InvertedIndex` là phần thiết kế dữ liệu của nhóm em, cùng được lưu trong DynamoDB.

## 5. Create Note Flow

Theo yêu cầu của đề bài, hệ thống cần có chức năng tạo và lưu ghi chú. Nhóm em dự kiến xử lý chức năng này theo các bước:

1. Người dùng nhập tiêu đề và nội dung ghi chú trên giao diện web.
2. Giao diện gửi yêu cầu đến API Gateway.
3. API Gateway chuyển yêu cầu đến Lambda.
4. Lambda xử lý dữ liệu và lưu nội dung Markdown vào S3.
5. Thông tin ghi chú được lưu vào DynamoDB.
6. Lambda xử lý nội dung ghi chú để xây dựng hoặc cập nhật Inverted Index.
7. Dữ liệu chỉ mục được lưu vào DynamoDB để phục vụ tìm kiếm.

Các bước trên là cách nhóm em dự kiến thực hiện chức năng tạo ghi chú và cập nhật chỉ mục.

## 6. Search Flow

Đề bài yêu cầu xây dựng chức năng tìm kiếm toàn văn bằng Inverted Index và TF-IDF, không sử dụng OpenSearch.

Nhóm em dự kiến thực hiện chức năng tìm kiếm như sau:

1. Người dùng nhập từ khóa cần tìm.
2. Giao diện gửi yêu cầu đến API Gateway.
3. API Gateway chuyển yêu cầu đến Lambda.
4. Lambda tìm kiếm các ghi chú liên quan trong bảng `InvertedIndex`.
5. Lambda tính điểm TF-IDF cho các ghi chú tìm được.
6. Các kết quả được sắp xếp theo điểm từ cao xuống thấp.
7. Danh sách kết quả được trả về giao diện web.

Đây là cách nhóm em dự kiến triển khai yêu cầu tìm kiếm của đề bài.

## 7. AWS Region

Theo quy định của AWS Learner Lab, nhóm em chỉ sử dụng các Region được cho phép:

- `us-east-1`
- `us-west-2`

Nhóm em dự kiến chọn một Region để triển khai thống nhất các tài nguyên của dự án, tránh việc phải quản lý tài nguyên ở nhiều khu vực khác nhau.

## 8. Security

Trong quá trình thực hiện dự án, nhóm em cần tuân thủ các quy định về quyền truy cập của AWS Learner Lab:

- Sử dụng LabRole hoặc LabInstanceProfile được cung cấp.
- Không tự tạo IAM User hoặc IAM Role mới.
- Không đưa AWS Access Key hoặc Secret Key lên GitHub.
- Bật Block Public Access cho S3 Bucket để tránh truy cập công khai không cần thiết.
- Chỉ sử dụng các quyền cần thiết để các dịch vụ hoạt động.

## 9. Monitoring

Nhóm em sử dụng Amazon CloudWatch để theo dõi hoạt động của các thành phần trong dự án.

Trong quá trình kiểm thử, nhóm em sẽ:
- Kiểm tra log của Lambda.
- Theo dõi lỗi khi xử lý các yêu cầu từ API Gateway.
- Kiểm tra quá trình lưu và tìm kiếm ghi chú.
- Dựa vào log để tìm nguyên nhân khi xảy ra lỗi.

## 10. Future Development

Sau khi hoàn thành phiên bản đầu tiên, dự án có thể tiếp tục phát triển theo các giai đoạn tiếp theo:

- **Phase 2:** Phát triển Semantic Search bằng Embeddings và pgvector để tìm kiếm dựa trên ý nghĩa của nội dung.
- **Phase 3:** Phát triển chức năng Real-time Collaboration và Access Control để hỗ trợ nhiều người cùng làm việc với ghi chú và quản lý quyền truy cập.
