# WEEK 4 WORKLOG

## Thông tin dự án
- Dự án: Markdown Notes Application with Self-Built Full-Text Search
- Nhóm: Serverless

## Thành viên 1 - 25110197 (Trưởng nhóm)
| Công việc | Giờ | Trạng thái |
|---|---:|---|
| Sửa 5 nhận xét tuần 3 |  |  |
| Cập nhật tài liệu, sơ đồ |  |  |
| Viết báo cáo, video |  |  |
| Tổng |  |  |

## Thành viên 2 - 25110205
| Công việc | Giờ | Trạng thái |
|---|---:|---|
| Kiểm thử trên máy và AWS |  |  |
| Benchmark, chi phí |  |  |
| Dọn tài nguyên |  |  |
| Tổng |  |  |

## Kết quả tuần
- Sửa 5 nhận xét tuần 3: số giờ, nDCG@5, ảnh w3-02/w3-11, khai báo AI, rải commit.
- Kiểm thử trên máy: pytest 23 passed, cfn-lint không lỗi (ảnh w4-01).
- Đánh giá tìm kiếm trên máy: cấu hình đang chạy (đơn+bigram, TF-IDF) đạt nDCG@5 = 0,814 (ảnh w4-02; đính chính số 0,808 ghi nhầm ở worklog tuần 3).
- Smoke test trên AWS: 30/30 (ảnh w4-03).
- Thử website bằng tay: các thao tác CRUD, tìm kiếm, tải tệp (ảnh w4-04).
- Giám sát: 9 alarm OK, dashboard MarkdownNotes (ảnh w4-05, w4-06).
- Benchmark /search: p50 155 ms, p95 323 ms, p99 1.992 ms (so với tuần 3: p50 160, p95 303, p99 1.900), throttle đã trả về 10/20 (ảnh w4-07).
- Chi phí: cấu hình Lambda, log, tag tài nguyên (ảnh w4-08); ngân sách Learner Lab đã dùng $0,6/$50 (ảnh w4-09).
- Dọn tài nguyên: *(điền sau khi xong Bước 8 — ảnh w4-10, w4-11, w4-12)*.

## Khai báo sử dụng AI
- Có sử dụng LLM/AI: Có.
- Claude: 
- ChatGPT: 
- Nhóm em tự triển khai, kiểm thử trên AWS và giải trình được mã nguồn.

## Minh chứng
Xem [evidence/week4/README.md](../evidence/week4/README.md).