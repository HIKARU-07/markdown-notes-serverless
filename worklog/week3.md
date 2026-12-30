# WEEK 3 WORKLOG

## Thông tin dự án
- Dự án: Markdown Notes Application with Self-Built Full-Text Search
- Nhóm: Serverless
- Thành viên: 25110197 Lê Bùi Minh Hiếu và 25110205 Phạm Minh Hoàng
- GVHD: Huỳnh Xuân Phụng
- Mã nguồn: https://github.com/HIKARU-07/markdown-notes-serverless
- Giai đoạn: Tuần 3 - tích hợp, bảo mật, giám sát CloudWatch và IaC
- Cách chia việc: 25110205 lo phần code, template, script, tài liệu và kiểm thử trên máy. 25110197 triển khai, kiểm thử trên AWS và chụp minh chứng. Ban đầu chỉ 25110197 vào được AWS Learner Lab, đêm 24/12 lab này bị khóa nên nhóm dựng lại trên lab của 25110205.

## Thành viên 1 - 25110197 (Trưởng nhóm) - Triển khai và kiểm thử trên AWS

| Công việc | Giờ | Trạng thái |
|---|---:|---|
| A1. Kiểm tra điều kiện môi trường, LabRole  | 0.5 | Done |
| A2. Dựng môi trường thử `-iac` từ template  | 1 | Done |
| A3. Chạy smoke test trên `-iac`, đạt 30/30  | 0.5 | Done |
| A4. Kiểm tra dashboard, 9 alarm và Logs Insights  | 2 | Done |
| A5. Kiểm tra CORS, phân quyền và giới hạn  | 1.5 | Done |
| A6. Kiểm tra website trên S3  | 1 | Done |
| A7. Chạy benchmark và thử ghi chú lớn  | 1 | Done |
| A8. Cutover môi trường chính  | 1.5 | Done |
| A9. Xử lý lab bị khóa, dựng lại từ template và chứng minh chạy lặp  | 2.5 | Done |
| A10. Đẩy minh chứng lên GitHub | 1 | Done |
| Tổng | 12.5 | |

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
- Đánh giá tìm kiếm trên máy: cấu hình đang chạy đạt nDCG@5 = 0,808; thêm biến thể bỏ dấu đạt 0,927. Nhóm em giữ nguyên cấu hình cho tuần này và để cải tiến sau.
- Cutover môi trường chính ngày 24/12, smoke test 30/30.
- Chạy lặp trên tài khoản `584024438082`: deploy lại không thay đổi, xóa 2 stack, dựng lại trong 2 phút 5 giây, smoke test 30/30.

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
- Claude lên kế hoạch, góp ý và bổ sung phương án soạn kế hoạch tuần 3, bản vá code, template CloudFormation, các script triển khai, kiểm thử và đánh giá; soạn nháp `api-spec.md`, worklog,  soạn thêm 20 ghi chú và 20 truy vấn cho bộ đánh giá.
- Chat GPT đọc và nhận xét ý tưởng, hướng triển khai tuần 3, đề xuất thêm ý tưởng và chỉ ra chỗ còn thiếu. Hỗ trợ code, hướng dẫn tìm và sửa lỗi, góp ý trong quá trình chỉnh sửa tài liệu.
- Nhóm em phân tích, triển khai, bác bỏ và nhận đề xuất ý tưởng của AI đã góp ý phù hợp với mục tiêu dự án hiện tại, đưa mã vào repo, chạy test trên máy, commit và tạo pull request, triển khai và kiểm thử trên AWS Learner Lab.

## Minh chứng
Xem [evidence/week3/README.md](../evidence/week3/README.md).

## Định hướng tuần 4 (26/12 - 01/01)

- Kiểm thử tổng thể: pytest, smoke test 30/30, website, benchmark và đánh giá tìm kiếm tiếng Việt.
- Tối ưu chi phí: rà chi phí theo dịch vụ, thời gian lưu log, cấu hình Lambda, throttle API và báo cáo chi phí cuối đợt.
- Dọn dẹp tài nguyên: xóa stack sau khi quay demo, kiểm tra không còn tài nguyên sót.
- Tài liệu: cập nhật sơ đồ kiến trúc, `docs/architecture.md`, tên tài nguyên và tài khoản đang dùng.
- Báo cáo: tổng hợp thiết kế, triển khai, bảo mật, giám sát, kết quả đo, chi phí, hạn chế, phân công và khai báo AI.
- Demo: quay video tối đa 10 phút, có hiện Account ID, Region và thời gian.
