# WEEK 3 WORKLOG

## Thông tin dự án
- Dự án: Markdown Notes Application with Self-Built Full-Text Search
- Nhóm: Serverless
- Thành viên: 25110197 Lê Bùi Minh Hiếu và 25110205 Phạm Minh Hoàng
- GVHD: Huỳnh Xuân Phụng
- Mã nguồn: https://github.com/HIKARU-07/markdown-notes-serverless
- Giai đoạn: Tuần 3 - tích hợp, bảo mật, giám sát CloudWatch và IaC
- Cách chia việc: chỉ bạn Hiếu vào được AWS Learner Lab. bạn Hoàng lo phần code, template, script, tài liệu và kiểm thử trên máy; bạn Hiếu triển khai, kiểm thử trên AWS và chụp minh chứng.

## Thành viên 1 - 25110197 (Trưởng nhóm) - Triển khai và kiểm thử trên AWS

| Công việc | Ảnh | Giờ ước lượng |
|---|---|---:|
| Kiểm tra môi trường, LabRole | w3-01, 18 | 0,5–1 |
| Dựng môi trường `-iac` | w3-04 | 1–1,5 |
| Smoke test trên `-iac` | w3-11 | 0,5–1 |
| Dashboard, alarm, Logs Insights | w3-10 đến 15 | 2–2,5 |
| CORS, phân quyền, giới hạn | w3-16, 17, 19, 20 | 1,5–2 |
| Kiểm tra website | w3-21 | 1 |
| Benchmark, ghi chú lớn | w3-22, 23 | 1–1,5 |
| Cutover môi trường chính | w3-24 | 1,5–2 |
| Xử lý lab bị khóa, dựng lại và chứng minh chạy lặp | w3-02, 05 đến 09, 25 | 2,5–3 |
| Tổng hợp, đẩy minh chứng | | 1–1,5 |
| **Tổng** | | **12,5–17** |

## Thành viên 2 - 25110205 - Code, template, script và tài liệu

| Công việc | Giờ | Trạng thái |
|---|---:|---|
| B1. Đưa bản vá backend vào repo, chạy test trên máy (23 test đạt) | 2 | Done |
| B2. Đưa template CloudFormation và script deploy vào repo, chạy `cfn-lint` | 2.5 | Done |
| B3. Đưa frontend mới vào repo (xem trước Markdown, tệp đính kèm) | 2 | Done |
| B4. Đưa smoke test, benchmark và dữ liệu demo vào repo | 1.5 | Done |
| B5. Mở rộng bộ đánh giá tiếng Việt (30 ghi chú, 32 truy vấn) | 0.5 | Done |
| B6. Cập nhật `docs/api-spec.md`, viết worklog và README minh chứng | 2.5 | Done |
| Tổng | 11 | |

## Kết quả tuần
- Nhóm em chuyển cách triển khai từ script CLI sang CloudFormation. Môi trường thử `-iac` dựng được trên AWS thật ngày 23/12.
- Smoke test trên `-iac` đạt 30/30: CRUD, tìm kiếm tiếng Việt, phân quyền theo chủ ghi chú, tệp đính kèm, CORS và xóa.
- 9 alarm ở trạng thái OK sau khi dựng. Khi gọi `indexer` với sự kiện sai cấu trúc, alarm `indexer-errors` chuyển sang ALARM.
- Đánh giá tìm kiếm trên máy: cấu hình đang chạy đạt nDCG@5 = 0,814; thêm biến thể bỏ dấu đạt 0,927. Nhóm em giữ nguyên cấu hình cho tuần này và để cải tiến sau.

## Năm điểm khác so với tuần 2
1. Mọi route theo `noteId` bắt buộc có `userId` và kiểm tra đúng chủ ghi chú.
2. Tạo và xóa ghi chú dùng giao dịch DynamoDB để bộ đếm `totalNotes` không bị lệch.
3. Tokenizer chuẩn hóa Unicode NFC, bỏ URL, thẻ HTML và từ quá dài.
4. CORS chỉ cho phép origin của trang web và `localhost`, không còn dùng `*`.
5. Hạ tầng được mô tả bằng template, có thêm dashboard, alarm và log dạng JSON.

## Hạn chế
- Chưa có xác thực người dùng, `userId` do client tự gửi.
- Chỉ mục cập nhật bất đồng bộ nên tìm ngay sau khi lưu có thể chưa thấy.

## Khai báo sử dụng AI
- Có sử dụng LLM/AI: Có.
- Claude triển khai, lên kế hoạch, góp ý và bổ sung phương án soạn kế hoạch tuần 3, bản vá code, template CloudFormation, các script triển khai, kiểm thử và đánh giá; soạn nháp `api-spec.md`, worklog, README minh chứng; soạn thêm 20 ghi chú và 20 truy vấn (kèm nhãn) cho bộ đánh giá.
- Chúng em phân tích, triển khai, bác bỏ và nhận đề xuất ý tưởng của AI đã góp ý phù hợp với mục tiêu dự án hiện tại, đưa mã vào repo, chạy test trên máy, commit và tạo pull request, triển khai và kiểm thử trên AWS Learner Lab.

## Minh chứng
Xem [evidence/week3/README.md](../evidence/week3/README.md).

## Định hướng tuần 4
Kiểm thử tổng thể, hoàn thiện minh chứng còn thiếu, tối ưu chi phí, dọn dẹp tài nguyên, viết báo cáo và quay demo.
