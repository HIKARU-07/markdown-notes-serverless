# Frontend

Giao diện của nhóm em chỉ là một trang HTML/CSS/JavaScript, không cần bước build nên mở ra sửa và chạy được ngay.

## 1. Cấu trúc

```text
frontend/
├── index.html
├── config.example.js
└── vendor/          # marked 18.4.0, DOMPurify 3.5.0
```

## 2. Chức năng

Trên trang này, người dùng có thể:

- Tạo, xem, sửa, xóa ghi chú; tìm kiếm có điểm TF-IDF.
- Xem trước Markdown, làm sạch bằng DOMPurify.
- Tải lên (tối đa 10 MB), liệt kê, tải về, xóa tệp đính kèm.

## 3. Chạy trên máy

Khi muốn thử nhanh trên máy, chúng em chạy:

```bash
cd frontend
cp config.example.js config.js   # điền ApiUrl
python -m http.server 8080
```

Mở `http://localhost:8080` (origin này được CORS cho phép mặc định). Không commit `config.js`.

## 4. Triển khai

Nhóm em dùng `bash infra/deploy_frontend.sh` để đưa giao diện lên bucket web và sinh `config.js`. Với môi trường thử thì thêm `SUFFIX=-iac`.
