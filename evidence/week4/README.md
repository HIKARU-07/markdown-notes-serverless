# Week 4 - AWS Evidence

Minh chứng tuần 4: kiểm thử tổng thể, benchmark và chi phí. Tài khoản Learner Lab `584024438082` (25110205), region `us-east-1`, chụp ngày 30/12/2026 (giờ Việt Nam).

## Danh mục

| Mã | Nội dung | Tệp |
|---|---|---|
| w4-01 | pytest 23 passed; cfn-lint chỉ có cảnh báo W3002 | [w4-01.png](../image/w4-01.png) |
| w4-02 | Đánh giá tìm kiếm, hai lần chạy giống nhau | [w4-02.png](../image/w4-02.png) |
| w4-03 | Smoke test 30/30 | [w4-03.png](../image/w4-03.png) |
| w4-04 | Website: danh sách ghi chú của `demo` | [w4-04-1.png](../image/w4-04-1.png) |
| w4-04 | Tạo ghi chú, xem trước, tìm thấy | [w4-04-2.png](../image/w4-04-2.png) |
| w4-04 | Sửa nội dung, từ cũ không còn khớp | [w4-04-3.png](../image/w4-04-3.png) |
| w4-04 | Đính kèm tệp | [w4-04-4.png](../image/w4-04-4.png) |
| w4-04 | Xóa ghi chú, tìm lại không còn | [w4-04-5.png](../image/w4-04-5.png) |
| w4-04 | Người dùng `demo2` không thấy ghi chú | [w4-04-6.png](../image/w4-04-6.png) |
| w4-05 | 9 cảnh báo CloudWatch ở trạng thái OK | [w4-05.png](../image/w4-05.png) |
| w4-06 | Dashboard: API Gateway, DynamoDB, thời gian theo route | [w4-06-1.png](../image/w4-06-1.png) |
| w4-06 | Dashboard: Lambda | [w4-06-2.png](../image/w4-06-2.png) |
| w4-07 | Benchmark /search, throttle trả về 10/20 | [w4-07.png](../image/w4-07.png), [benchmark.csv](benchmark.csv) |
| w4-08 | Tài nguyên có tag `Project=MarkdownNotes` | [w4-08-1.png](../image/w4-08-1.png) |
| w4-08 | Cấu hình Lambda, thời gian lưu log, chế độ bảng DynamoDB | [w4-08-2.png](../image/w4-08-2.png) |
| w4-09 | Ngân sách lúc 15:46: đã dùng 0,6 / 50 USD | [w4-09.png](../image/w4-09.png) |

## Kết quả benchmark

200 request, song song 5, không lỗi. Throttle được nâng tạm lên 100/200 khi đo.

| Chỉ số | Tuần 3 | Tuần 4 |
|---|---:|---:|
| p50 | 160 ms | 155 ms |
| p95 | 303 ms | 323 ms |
| p99 | 1.900 ms | 1.992 ms |

## Ghi chú

- Đánh giá tìm kiếm: script cũ cho nDCG@5 = 0,808 hoặc 0,814 tùy lần chạy do thứ tự token không cố định. Tình trạng hiện tại: đã sửa, cấu hình đang chạy đạt 0,814.
- Danh sách Lambda và log group trong w4-08 có thêm một số hàm không thuộc template thuộc phạm vi đồ án do nhóm tạo nên để mặc định.
- Ngân sách Learner Lab cập nhật trễ, 0,6 USD chưa phải số cuối.