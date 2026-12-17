# WEEK 2 WORKLOG

## Thông tin dự án
- Dự án: Markdown Notes Application with Self-Built Full-Text Search
- Nhóm: Serverless
- Thành viên: 25110197 Lê Bùi Minh Hiếu và 25110205 Phạm Minh Hoàng
- GVHD: Huỳnh Xuân Phụng
- Mã nguồn: https://github.com/HIKARU-07/markdown-notes-serverless
- Giai đoạn: Tuần 2 triển khai chức năng cốt lõi trên AWS
- Nguyên tắc chia việc: chỉ một thành viên vào được môi trường AWS Learner Lab. Thành viên 2 (B) cài đặt code và kiểm thử trên máy bằng AWS giả lập (moto), có sự hỗ trợ của thành viên 1 (A) về thông tin môi trường AWS thật. Thành viên 1 triển khai và kiểm thử code đó trên AWS thật, rồi phản hồi lỗi cho B. Hai thành viên cùng triển khai code trong quá trình làm việc để hiểu rõ về hệ thống.

## Thành viên 1 - 25110197 (Trưởng nhóm) - Triển khai, kiểm thử trên AWS và hỗ trợ code cho B

| Công việc | Giờ | Trạng thái |
|---|---:|---|
| A1. Chuẩn bị CloudShell, clone repo, kiểm tra tài nguyên tuần 1 (bucket, 2 bảng) và projection của 2 GSI (UserIndex = ALL, NoteIdIndex = KEYS_ONLY); cung cấp cho B thông tin cấu hình thật (tên bucket, tên bảng, GSI) để code khớp với AWS | 1 | Done |
| A2. Chạy `01_lambda.sh` tạo 3 hàm Lambda (notes-api, search-api, indexer), đọc hiểu từng hàm, test trực tiếp bằng `lambda invoke` | 1.5 | Done |
| A3. Chạy `02_s3_trigger.sh`: CORS bucket, trigger S3 → indexer (prefix `notes/`, suffix `.md`), kiểm tra bằng CLI | 1.5 | Done |
| A4. Chạy `03_api.sh`: HTTP API, 2 integration, 8 route, stage `$default`, kiểm tra route và CORS; gửi địa chỉ API cho B để thử frontend | 2 | Done |
| A5. Test đầu-cuối trên AWS thật bằng curl (tạo, xem, sửa, xóa, tìm kiếm, userId khác, mã lỗi, CORS), đọc CloudWatch Logs; báo kết quả và lỗi cho B để B sửa code | 2 | Done |
| A6. Test presigned URL (PUT tệp lên S3, tải xuống, từ chối tên tệp không hợp lệ) | 1 | Done |
| A7. Chụp minh chứng (có Account ID, Region, giờ), cập nhật `infra/README.md`, viết `evidence/week2/README.md` | 1 | Done |
| Buổi đọc code chéo với B | 1 | Done |
| Tổng | 11 | |

Sản phẩm bàn giao: 3 hàm Lambda, trigger S3, CORS bucket và HTTP API chạy trên AWS; thư mục `evidence/week2/` cùng ảnh trong `evidence/image/`; `infra/README.md` đã cập nhật; phần worklog này.

## Thành viên 2 - 25110205 - Cài đặt code và kiểm thử trên máy 

| Công việc | Giờ | Trạng thái |
|---|---:|---|
| B1. Chuẩn bị môi trường: chép code vào repo, cài `pytest`, `boto3`, `moto`, chạy pytest, đọc `docs/api-spec.md` và `tokenizer.py` | 1 | Done |
| B2. Cài đặt `common.py`, `notes_api.py` (CRUD, presigned URL đính kèm), thêm test các trường hợp lỗi (thiếu trường, `noteId` không tồn tại, `userId` không khớp) | 2 | Done |
| B3. Cài đặt `scoring.py` (TF-IDF, IDF = `log(1 + N/df)`), `search_api.py` (bắt buộc `userId`), thêm test TF-IDF | 1.5 | Done |
| B4. Cài đặt `indexer.py`, `index_store.py`, `tokenizer.py` (lập chỉ mục tiêu đề + nội dung, xóa token cũ qua `NoteIdIndex`), test dữ liệu tiếng Việt có dấu | 1.5 | Done |
| B5. Cài đặt frontend `index.html`, chạy local, thử với API thật do A gửi, báo lỗi cho A | 2 | Done |
| B6. Cập nhật `docs/api-spec.md`, `docs/architecture.md`, `docs/data-model.md`, worklog tuần 2, khai báo AI | 1 | Done |
| Buổi đọc code chéo với A | 1 | Done |
| Tổng | 10 | |


Sản phẩm bàn giao: mã nguồn trong `backend/` và `frontend/`, bộ test pytest (11 test pass trên máy, ảnh `w2-17`), tài liệu `docs/` đã cập nhật, phần worklog này.

## Kết quả tuần
- B cài đặt code Lambda, script triển khai, frontend và test; A triển khai và kiểm thử trên AWS thật, phản hồi lỗi để B hoàn thiện.
- Triển khai 3 hàm Lambda (Python 3.12, LabRole), dùng chung một gói `build.zip`, mỗi hàm một handler.
- Cấu hình trigger S3 → `indexer` và CORS bucket (PUT, GET) bằng `02_s3_trigger.sh`.
- Tạo HTTP API `markdown-notes-api` với 8 route (7 route notes-api, 1 route search-api), stage `$default` auto-deploy, CORS.
- Kiểm thử đầu-cuối trên AWS thật: tạo ghi chú thì chỉ mục tự cập nhật (token `lambda` có tf = 2, tổng 24 token); tìm kiếm xếp hạng TF-IDF; sửa ghi chú thì token cũ bị xóa, token mới được thêm; xóa ghi chú thì S3, DynamoDB và chỉ mục đều sạch; mã lỗi 400/404 đúng; presigned URL tải lên trả 200.
- Đọc log CloudWatch của indexer (dòng kết quả `noteId`, `tokens`, `removed`).
- Bộ test pytest trên máy (moto): 11 test pass. Test này chứng minh logic đúng, còn việc chạy trên AWS thật được chứng minh bằng minh chứng E01 đến E16.
- Tag `Project=MarkdownNotes`, `Owner=25110197` có trên cả 7 tài nguyên (2 bảng DynamoDB, 3 Lambda, bucket S3, HTTP API).
- Chưa làm (dự kiến tuần 3): giám sát CloudWatch chi tiết, siết CORS (`AllowedOrigins` đang là `*`), chuyển script thành IaC, chọn nơi đặt frontend.

## Ba quyết định kỹ thuật
1. API Gateway HTTP API (không dùng REST API): rẻ hơn, ít bước cấu hình hơn, có sẵn CORS, event gửi vào Lambda có trường `routeKey`; đề không cần API key hay usage plan.
2. Triển khai bằng AWS CLI trong CloudShell qua 3 script trong `backend/deploy/`: chạy lại được, nằm trong Git, tuần 3 dễ chuyển thành template IaC hơn thao tác Console.
3. Frontend chạy trên máy ở tuần 2, tuần 3 mới chọn nơi đặt. Nếu dùng S3 static website thì phải là bucket riêng (bucket dữ liệu giữ Block Public Access) và cần kiểm tra Learner Lab có cho mở public hay không.

## Năm điểm khác thiết kế tuần 1
1. IDF dùng `log(1 + N/df)` thay `log(N/df)`: công thức gốc cho điểm 0 khi từ có trong mọi ghi chú hoặc chỉ có 1 ghi chú, nên mọi kết quả đều 0 điểm.
2. Tiêu đề cũng được lập chỉ mục, nên indexer đọc tiêu đề từ DynamoDB.
3. Tạo ghi chú ghi DynamoDB trước, S3 sau, vì ghi S3 kích hoạt indexer ngay và indexer cần bản ghi đã có sẵn.
4. Sửa ghi chú luôn ghi lại file `.md` (kể cả khi chỉ đổi tiêu đề) để S3 kích hoạt indexer lập chỉ mục lại.
5. `GET /search` bắt buộc có `userId` để không lộ ghi chú của người khác; xóa ghi chú do notes-api làm trực tiếp (bản ghi, token trong chỉ mục, file `.md`, tệp đính kèm), không qua sự kiện S3.

## Khai báo sử dụng AI
- Có sử dụng LLM/AI: Có.
- Claude hỗ trợ giải thích và phân tích code Lambda, script triển khai, frontend và test.
- B cài đặt code, A hỗ trợ viết code; A triển khai và kiểm thử trên AWS, B chạy test trên máy. 
- Phần triển khai và kiểm thử trên AWS Learner Lab do nhóm thực hiện.
- Số giờ trong worklog là số giờ thực tế.

## Minh chứng
Xem [evidence/week2/README.md](../evidence/week2/README.md).

## Định hướng tuần 3
Theo kế hoạch đề tài: tích hợp, bảo mật, giám sát CloudWatch và tự động hóa IaC.
- IaC: chuyển 3 script `backend/deploy/` thành template CloudFormation hoặc SAM (nếu Learner Lab hỗ trợ), triển khai lại từ template để kiểm tra chạy lặp được.
- Giám sát (CloudWatch): tạo dashboard và alarm cho 3 Lambda (số lỗi, thời gian chạy, số lần gọi), đặt thời gian lưu log, chụp minh chứng.
- Bảo mật: siết CORS (`AllowedOrigins` đang là `*`), rà lại quyền LabRole, giữ Block Public Access cho bucket dữ liệu, kiểm tra tag `Project`/`Owner` trên mọi tài nguyên.
- Frontend: chọn nơi đặt (S3 static website bằng bucket riêng nếu Learner Lab cho phép mở public), cập nhật địa chỉ API.
- Chất lượng tìm kiếm: thử dữ liệu tiếng Việt có dấu trên AWS thật, đo thời gian phản hồi của `GET /search`.
- Tài liệu: cập nhật `infra/README.md`, `docs/architecture.md`, viết worklog và minh chứng tuần 3.
- Chi phí: chụp ngân sách Learner Lab đầu và cuối mỗi buổi để có số liệu cho báo cáo chi phí cuối đợt. Chưa xóa tài nguyên, việc dọn dẹp làm ở tuần 4.
