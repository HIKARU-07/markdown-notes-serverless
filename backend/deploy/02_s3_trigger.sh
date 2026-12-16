#!/usr/bin/env bash
# Cho phép trình duyệt PUT thẳng lên S3 (CORS) và gắn trigger S3 -> indexer.
set -euo pipefail
source "$(dirname "$0")/config.sh"

aws s3api put-bucket-cors --bucket "$BUCKET" --cors-configuration '{
  "CORSRules": [{
    "AllowedOrigins": ["*"],
    "AllowedMethods": ["PUT", "GET"],
    "AllowedHeaders": ["*"],
    "MaxAgeSeconds": 3000
  }]
}'

IDX_ARN=$(aws lambda get-function --function-name indexer --query Configuration.FunctionArn --output text)

# S3 phải được phép gọi Lambda (resource-based policy trên hàm indexer)
aws lambda add-permission --function-name indexer --statement-id s3-invoke \
  --action lambda:InvokeFunction --principal s3.amazonaws.com \
  --source-arn "arn:aws:s3:::${BUCKET}" --source-account "$ACCOUNT" 2>/dev/null \
  || echo "(quyền s3-invoke đã có sẵn)"

# Chỉ file notes/*.md mới kích hoạt indexer, tệp đính kèm thì không
aws s3api put-bucket-notification-configuration --bucket "$BUCKET" \
  --notification-configuration '{
    "LambdaFunctionConfigurations": [{
      "LambdaFunctionArn": "'"$IDX_ARN"'",
      "Events": ["s3:ObjectCreated:*"],
      "Filter": {"Key": {"FilterRules": [
        {"Name": "prefix", "Value": "notes/"},
        {"Name": "suffix", "Value": ".md"}
      ]}}
    }]
  }'
echo "Xong: CORS + trigger S3 -> indexer"
