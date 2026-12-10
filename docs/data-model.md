# Data Model – Markdown Notes Application

## 1. Tổng quan

Trong quá trình xây dựng ứng dụng ghi chú Markdown thì nhóm cần lưu trữ hai loại dữ liệu chính là nội dung ghi chú và thông tin liên quan đến ghi chú đó. Ngoài ra hệ thống còn cần phải lưu dữ liệu phục vụ chức năng tìm kiếm nội dung.

Sau khi tra cứu, tìm hiểu về các dịch vụ AWS được sử dụng trong đề tài, nhóm em đã lựa chọn Amazon S3 và Amazon DynamoDB để thực hiện các công việc lưu trữ khác nhau.

Cụ thể

- **Amazon S3:** Dùng để lưu nội dung ghi chú dưới dạng file Markdown md và các file đính kèm như hình ảnh, PDF.
- **Amazon DynamoDB:** Dùng để lưu thông tin của ghi chú và dữ liệu chỉ mục từ khóa phục vụ tìm kiếm.

Nhóm không lưu trực tiếp toàn bộ nội dung file vào DynamoDB mà chỉ lưu đường dẫn đến file trên S3. Khi mà người dùng muốn xem một ghi chú thì hệ thống có thể dựa vào thông tin trong DynamoDB để tìm đúng file cần lấy từ S3.

Việc phân chia như vậy giúp dữ liệu được quản lý rõ ràng hơn đồng thời tránh việc lưu trữ các file có dung lượng lớn trong bảng dữ liệu dùng để truy vấn.

## 2. Cấu trúc lưu trữ trên Amazon S3

Nhóm dự kiến sử dụng một S3 Bucket để chứa các file của ứng dụng. Bên trong Bucket dữ liệu được chia thành hai nhóm là ghi chú và file đính kèm.

Cấu trúc dự kiến:

```
markdown-notes-bucket/
│
├── notes/
│   ├── note_001.md
│   ├── note_002.md
│   └── note_003.md
│
└── attachments/
    ├── note_001/
    │   ├── image.png
    │   └── document.pdf
    │
    └── note_002/
        └── screenshot.jpg
```

**Ý nghĩa của từng đường dẫn:**

| Đường dẫn | Chức năng |
|---|---|
| `notes/<note_id>.md` | Lưu nội dung của từng ghi chú Markdown. |
| `attachments/<note_id>/<tên_file>` | Lưu các file được đính kèm vào ghi chú tương ứng. |

Ví dụ, một ghi chú có ID là `note_001` sẽ có file nội dung tại:

`notes/note_001.md`

Nếu người dùng đính kèm thêm hình ảnh `image.png`, file đó sẽ được lưu tại:

`attachments/note_001/image.png`

Nhóm em sử dụng note_id trong đường dẫn để có thể dễ dàng xác định file đính kèm thuộc ghi chú nào. Khi cần lấy nội dung, file đính kèm ứng dụng có thể sử dụng đường dẫn phù hợp để truy cập S3.

## 3. Thiết kế bảng dữ liệu trên Amazon DynamoDB

Đối với DynamoDB, nhóm dự kiến tạo hai bảng chính là `NotesMetadata` và `InvertedIndex`. Mỗi bảng đảm nhận một nhiệm vụ riêng trong quá trình hoạt động của ứng dụng.

### 3.1. Bảng NotesMetadata

Bảng `NotesMetadata` được sử dụng để lưu thông tin cơ bản của các ghi chú. Những thông tin này giúp hệ thống quản lý ghi chú mà không cần phải đọc nội dung file từ S3 mỗi lần truy vấn.

Các thuộc tính dự kiến:

| Tên thuộc tính | Kiểu dữ liệu | Mô tả |
|---|---|---|
| `note_id` | String | Partition Key, mã định danh của mỗi ghi chú. |
| `title` | String | Tiêu đề ghi chú. |
| `s3_key` | String | Đường dẫn đến file Markdown trên S3. |
| `tags` | List of String | Các thẻ được gắn cho ghi chú. |
| `updated_at` | String | Thời gian cập nhật gần nhất của ghi chú. |

Ví dụ một bản ghi trong bảng:

```json
{
  "note_id": "note_001",
  "title": "Introduction to AWS",
  "s3_key": "notes/note_001.md",
  "tags": ["AWS", "Cloud"],
  "updated_at": "2026-12-11T01:00:00Z"
}
```

Trong bảng này note_id được chọn làm Partition Key vì mỗi ghi chú cần có một mã riêng để phân biệt với các ghi chú khác.

Khi người dùng chọn một ghi chú thì hệ thống có thể tìm thông tin tương ứng thông qua note_id. Sau đó ứng dụng lấy giá trị s3_key để truy cập nội dung Markdown được lưu trên S3.

### 3.2. Bảng InvertedIndex

Đối với chức năng tìm kiếm, nhóm sử dụng Inverted Index (chỉ mục đảo ngược) để hỗ trợ tìm kiếm nội dung trong các ghi chú.

Khi có nhiều ghi chú sẽ khiến việc tìm kiếm bằng cách kiểm tra nội dung từng file sẽ không thuận tiện. Vì vậy, nhóm em quyết định chọn cách lưu các từ khóa cùng với mã ghi chú có chứa từ khóa đó vào bảng InvertedIndex.

Nhờ cách lưu trữ này khi mà xngười dùng nhập một từ khóa, hệ thống có thể dựa vào bảng chỉ mục để tìm ra những ghi chú liên quan.

Bảng có các thuộc tính sau:

| Tên thuộc tính | Kiểu dữ liệu | Mô tả |
|---|---|---|
| `term` | String | Partition Key, lưu từ khóa cần tìm kiếm. |
| `note_id` | String | Sort Key, mã ghi chú có chứa từ khóa đó. |
| `tf` | Number | Số lần từ khóa xuất hiện trong ghi chú (Term Frequency). |

Ví dụ dữ liệu:

| term (PK) | note_id (SK) | tf |
|---|---|---:|
| AWS | note_001 | 3 |
| Cloud | note_001 | 2 |
| Python | note_002 | 5 |
| Programming | note_002 | 2 |
| AWS | note_003 | 1 |

Có thể hiểu đơn giản, nếu từ khóa `AWS` xuất hiện trong hai ghi chú thì bảng sẽ có hai bản ghi tương ứng với cùng giá trị `term = AWS`, nhưng có `note_id` khác nhau.

Trong đó:

- `term`: Dùng để xác định từ khóa mà người dùng đang tìm kiếm.
- `note_id`: Cho biết ghi chú nào có chứa từ khóa đó.
- `tf`: Cho biết từ khóa xuất hiện bao nhiêu lần trong nội dung ghi chú.

Ví dụ, khi người dùng tìm kiếm từ khóa AWS, hệ thống sẽ truy vấn bảng `InvertedIndex` với Partition Key là AWS. Kết quả trả về sẽ chứa những ghi chú có từ khóa này.

Ngoài ra, giá trị tf còn được sử dụng trong quá trình tính điểm TF-IDF để đánh giá mức độ liên quan giữa nội dung ghi chú và từ khóa tìm kiếm.

## 4. Tổng kết

Qua quá trình thiết kế, nhóm em xác định cách lưu trữ dữ liệu của ứng dụng như sau:

| Dịch vụ | Vai trò |
|---|---|
| Amazon S3 | Lưu nội dung Markdown và các file đính kèm. |
| Amazon DynamoDB | Lưu thông tin ghi chú và chỉ mục từ khóa. |
| AWS Lambda | Xử lý nội dung ghi chú và cập nhật chỉ mục tìm kiếm khi có thay đổi. |
| Amazon API Gateway | Tiếp nhận các yêu cầu từ phía ứng dụng và chuyển đến backend xử lý. |

Với cách thiết kế này nội dung ghi chú và dữ liệu phục vụ tìm kiếm được tách riêng. Đây là cơ sở để nhóm tiếp tục triển khai các chức năng sau này
Hiện tại đây là mô hình dữ liệu dự kiến cho phiên bản đầu tiên của ứng dụng. Vì thế có thể sẽ có một số chi tiết có thể được điều chỉnh trong quá trình thực hiện.