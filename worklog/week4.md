# WEEK 4 WORKLOG

## Thông tin dự án
- Dự án: Markdown Notes Application with Self-Built Full-Text Search
- Nhóm: Serverless

## Thành viên 1 - 25110197 (Trưởng nhóm)
| Công việc | Giờ | Trạng thái |
|---|---:|---|
| Sửa 5 nhận xét tuần 3 | 2 | Done |
| Cập nhật tài liệu, sơ đồ | 3.5 | Done |
| Viết báo cáo, video | 4 | Done |
| Tổng | 9.5 | |

## Thành viên 2 - 25110205
| Công việc | Giờ | Trạng thái |
|---|---:|---|
| Kiểm thử trên máy và AWS | 2 | Done |
| Benchmark, chi phí | 3 | Done |
| tạo slide để quay demo, chỉnh sửa video | 3 | Done |
| Dọn tài nguyên |  Không thực hiện được: cả 2 tài khoản Learner Lab của nhóm đã bị khóa trước khi dọn (phần Hạn chế) |  |
| Tổng | 8 | |

## Kết quả tuần
- Sửa các nhận xét tuần 3: số giờ, nDCG@5, ảnh w3-02/w3-11, khai báo AI.
- Kiểm thử trên máy: pytest 23 passed, cfn-lint không lỗi (ảnh w4-01).
- Đánh giá tìm kiếm trên máy: cấu hình đang chạy (đơn+bigram, TF-IDF) đạt nDCG@5 = 0,814 (ảnh w4-02; số 0,808 ở worklog tuần 3 là do thứ tự token không cố định giữa các lần chạy, đã sửa).
- Smoke test trên AWS: 30/30 (ảnh w4-03).
- Thử website bằng tay: các thao tác CRUD, tìm kiếm, tải tệp (ảnh w4-04).
- Giám sát: 9 alarm OK, dashboard MarkdownNotes (ảnh w4-05, w4-06).
- Benchmark /search: p50 155 ms, p95 323 ms, p99 1.992 ms (so với tuần 3: p50 160, p95 303, p99 1.900), throttle đã trả về 10/20 (ảnh w4-07).
- Chi phí: cấu hình Lambda, log, tag tài nguyên (ảnh w4-08); ngân sách Learner Lab đã dùng $0,6/$50 (ảnh w4-09).
- Dọn tài nguyên: không thực hiện được. Sau khi chụp minh chứng tuần 4 (30/12, ảnh w4-01 đến w4-09), cả 2 tài khoản Learner Lab của nhóm em đều bị khóa, không còn đăng nhập được để xóa stack. Tài nguyên hiện vẫn còn trên tài khoản, nhóm không có cách nào xóa thủ công trong tình trạng này.

## Hạn chế
- Do mất quyền truy cập cả 2 tài khoản Learner Lab ngay sau khi lấy xong minh chứng tuần 4, nhóm không quay được demo trực tiếp trên web/AWS. Video demo tuần 4 được quay bằng local (chạy giao diện/thao tác trên máy), kèm các ảnh minh chứng đã chụp trước đó trên AWS thật để chứng minh các kết quả đã đạt.
- Không xóa được tài nguyên cuối đợt, chi phí cuối cùng lấy theo ảnh w4-09 (0,6/50 USD), hiện tại chi phí cuối cùng của nhóm là 0,7/50 USD

## Khai báo sử dụng AI
- Có sử dụng LLM/AI: Có (Claude và ChatGPT).
- Claude: rà soát và chỉnh sửa `worklog/week4.md`, `infra/README.md`, `docs/data-model.md`, tuần 4.
- ChatGPT: nhận xét tổng thể, giúp cải thiện giao diện html mới. Đóng góp ý kiến và hỗ trợ trong giai đoạn làm các công việc.
- Nhóm em tự triển khai, kiểm thử trên AWS và giải trình mã nguồn.

## Minh chứng
Xem [evidence/week4/README.md](../evidence/week4/README.md).
