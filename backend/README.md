# Backend

## 1. Overview

Backend là phần xử lý các chức năng chính của ứng dụng Markdown Notes Application. Nhóm em sẽ xây dựng Backend để thực hiện các chức năng quản lý ghi chú và tìm kiếm nội dung.

Nhóm em dự kiến sử dụng AWS Lambda để xử lý các yêu cầu gửi từ người dùng thông qua API Gateway.

## 2. Planned Technology

Trong quá trình thực hiện Backend, nhóm em dự kiến sử dụng các công nghệ và dịch vụ sau:

- Python 3.12 (dự kiến)
- AWS Lambda
- Amazon API Gateway
- Amazon S3
- Amazon DynamoDB
- CloudWatch

## 3. Project Structure

Nhóm em tham khảo dự kiến sắp xếp các thư mục Backend như sau:

```text
backend/
│
├── functions/
│   ├── create_note/
│   ├── get_notes/
│   ├── update_note/
│   ├── delete_note/
│   └── search_notes/
│
├── shared/
│   ├── tokenizer.py
│   ├── s3_service.py
│   ├── dynamodb_service.py
│   └── index_builder.py
│
├── tests/
│   └── test_tokenizer.py
│
├── requirements.txt
└── README.md
```

Các thư mục sẽ được sử dụng để phân chia những chức năng khác nhau, giúp nhóm em dễ quản lý và chỉnh sửa code trong quá trình thực hiện.

## 4. Main Functions

### Notes Management

Backend sẽ hỗ trợ các chức năng quản lý ghi chú cơ bản:

- Create Note: Tạo ghi chú mới.
- Get Notes: Lấy danh sách ghi chú.
- Get Note Detail: Xem nội dung chi tiết của ghi chú.
- Update Note: Chỉnh sửa ghi chú.
- Delete Note: Xóa ghi chú.

### Search

Đối với chức năng tìm kiếm, nhóm em dự kiến thực hiện các bước:

- Chuyển nội dung văn bản về chữ thường.
- Tách nội dung thành các từ (Tokenization).
- Tạo Inverted Index để lưu thông tin các từ xuất hiện trong ghi chú.
- Sử dụng TF-IDF để tính điểm cho kết quả tìm kiếm.
- Sắp xếp kết quả theo mức độ phù hợp với từ khóa tìm kiếm.

## 5. Data Storage

Trong dự án, nhóm em dự kiến sử dụng hai dịch vụ để lưu trữ dữ liệu:

**Amazon S3:**
- Lưu nội dung ghi chú dưới dạng Markdown.
- Lưu các tệp đính kèm của ghi chú.

**Amazon DynamoDB:**
- Lưu thông tin cơ bản của các ghi chú (`MarkdownNotes`: tiêu đề, đường dẫn S3, người dùng, thời gian cập nhật).
- Lưu Inverted Index (`MarkdownInvertedIndex`: token, noteId, tf), kèm GSI `NoteIdIndex` để xóa chỉ mục cũ khi sửa hoặc xóa ghi chú.

Chi tiết xem `docs/data-model.md`.

## 6. Development Status

- Đã hoàn thành: module tách từ `tokenizer` (chữ thường, tách từ, bigram) và test đơn vị.
- Chưa làm: các hàm Lambda và tích hợp với S3/DynamoDB (tuần 2).

Chạy test:

```bash
pip install pytest
python -m pytest backend/tests
```
