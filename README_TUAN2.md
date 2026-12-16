# Tuần 2 - cách chạy

Test trên máy (không cần AWS):
    cd backend && pip install pytest boto3 moto && python -m pytest tests -q

Triển khai (trong CloudShell, thư mục backend/deploy):
    bash 01_lambda.sh && bash 02_s3_trigger.sh && bash 03_api.sh

Frontend (trên máy): cd frontend && python -m http.server 8080  -> mở http://localhost:8080
