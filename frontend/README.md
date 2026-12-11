# Frontend

## 1. Overview

Frontend là phần giao diện mà người dùng sẽ trực tiếp sử dụng khi truy cập ứng dụng Markdown Notes Application.

Nhóm em dự kiến xây dựng một giao diện web đơn giản để người dùng có thể quản lý ghi chú và tìm kiếm nội dung.

## 2. Planned Technology

Nhóm em dự kiến sử dụng các công nghệ sau:

- HTML5: Xây dựng cấu trúc giao diện.
- CSS3: Trang trí và định dạng giao diện.
- JavaScript: Xử lý các thao tác trên trang web.
- Fetch API: Gửi yêu cầu và nhận dữ liệu từ Backend.

## 3. Main Features

Giao diện sẽ hỗ trợ các chức năng chính:

- Create Notes: Tạo ghi chú mới.
- View Notes: Xem danh sách và nội dung ghi chú.
- Edit Notes: Chỉnh sửa ghi chú.
- Delete Notes: Xóa ghi chú.
- Upload Attachments: Tải tệp đính kèm lên ghi chú.
- Search Notes: Tìm kiếm ghi chú theo từ khóa.
- Display Search Results: Hiển thị kết quả tìm kiếm theo mức độ phù hợp.

## 4. Planned Structure

Nhóm em dự kiến sắp xếp các file Frontend như sau:

```text
frontend/
│
├── index.html
├── css/
│   └── style.css
│
├── js/
│   └── app.js
│
└── README.md
```

Trong đó:
- `index.html`: Chứa cấu trúc chính của trang web.
- `style.css`: Định dạng giao diện.
- `app.js`: Xử lý các chức năng và thao tác của người dùng.

## 5. API Integration

Frontend sẽ kết nối với Backend thông qua Amazon API Gateway.

Khi người dùng thực hiện các thao tác như xem danh sách ghi chú hoặc tìm kiếm, JavaScript sẽ sử dụng Fetch API để gửi yêu cầu đến Backend và nhận dữ liệu trả về để hiển thị trên giao diện.

Ví dụ lấy danh sách ghi chú:

```javascript
fetch(`${API_BASE_URL}/notes`)
  .then(response => response.json())
  .then(data => {
    console.log(data);
  });
```

`API_BASE_URL` là địa chỉ API Gateway và sẽ được cấu hình sau khi nhóm em triển khai API.

## 6. Development Status

Hiện tại, nhóm chưa triển khai giao diện. Trong tuần 1, nhóm mới hoàn thành việc thiết kế kiến trúc và chuẩn bị hạ tầng AWS (xem `docs/architecture.md`).

Giao diện sẽ được xây dựng từ tuần 2 sau khi API cơ bản hoạt động. Cách đặt giao diện web (S3 static website bằng bucket riêng hoặc cách khác) sẽ được quyết định ở tuần 2.
