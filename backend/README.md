# Backend

Phần backend của nhóm em viết bằng Python 3.12, chạy trên AWS Lambda và lưu dữ liệu ở Amazon S3, DynamoDB.

## 1. Cấu trúc

```text
backend/
├── lambda/
│   ├── notes_api.py    # CRUD ghi chú, tệp đính kèm, kiểm tra chủ ghi chú
│   ├── search_api.py   # GET /search
│   ├── indexer.py      # lập chỉ mục khi S3 lưu notes/*.md
│   ├── common.py       # client AWS, response, log JSON, api_handler
│   ├── index_store.py  # đọc/ghi chỉ mục ngược
│   ├── scoring.py      # TF-IDF, idf = log(1 + N/df)
│   └── tokenizer.py    # NFC, làm sạch, từ đơn và bigram
├── tools/reindex_all.py
├── tests/
└── deploy/             # script tuần 2, giữ làm lịch sử
```

Cả ba hàm dùng chung mã trong `lambda/`, biến môi trường `BUCKET`, `NOTES_TABLE`, `INDEX_TABLE`.

## 2. Hành vi chính

Khi đọc code, có mấy điểm nhóm em thấy cần lưu ý:

- Route theo `noteId` cần `?userId=` (400 nếu thiếu, 403 nếu sai chủ).
- Tạo/xóa ghi chú cập nhật `totalNotes` trong cùng giao dịch.
- Truy vấn tối đa 200 ký tự và 30 token; trả tối đa 20 kết quả.
- Chỉ mục cập nhật bất đồng bộ. Hợp đồng API: [docs/api-spec.md](../docs/api-spec.md).

## 3. Kiểm thử trên máy

Trước khi đưa lên AWS, chúng em chạy test trên máy bằng moto (AWS giả lập):

```bash
pip install pytest boto3 moto
python -m pytest backend/tests -q    # 23 passed
```

## 4. Dựng lại chỉ mục

Nếu chỉ mục tìm kiếm bị lệch so với dữ liệu gốc, có thể dựng lại như sau. Nên chạy thử với `--dry-run` trước:

```bash
cd backend
BUCKET=<bucket> NOTES_TABLE=<bảng> INDEX_TABLE=<bảng> python3 tools/reindex_all.py --dry-run
```

Bỏ `--dry-run` để ghi thật.
