# Gói vá tuần 3 (giải nén đè lên thư mục gốc repo markdown-notes-serverless)

Kiểm chứng trên máy: `cd backend && python -m pytest tests -q` -> 23 passed; `cfn-lint infra/*.yaml` -> 0 lỗi.
Không có dòng nào trong gói này đã chạy trên AWS Learner Lab: A chạy theo runbook trong tài liệu kế hoạch.
Thêm vào .gitignore: frontend/config.js
Phiên bản thư viện: marked 18.4.0 (lib/marked.umd.js), DOMPurify 3.5.0 (dist/purify.min.js).
