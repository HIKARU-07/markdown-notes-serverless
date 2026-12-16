#!/usr/bin/env bash
# Đóng gói và tạo/cập nhật 3 hàm Lambda. Chạy lại bao nhiêu lần cũng được.
set -euo pipefail
source "$(dirname "$0")/config.sh"
cd "$(dirname "$0")/.."

rm -f build.zip
(cd lambda && zip -q -r ../build.zip . -x "__pycache__/*" "*.pyc")

deploy() {  # $1=tên hàm  $2=handler  $3=timeout(giây)
  local ENV="Variables={BUCKET=$BUCKET,NOTES_TABLE=$NOTES_TABLE,INDEX_TABLE=$INDEX_TABLE}"
  if aws lambda get-function --function-name "$1" >/dev/null 2>&1; then
    aws lambda update-function-code --function-name "$1" --zip-file fileb://build.zip >/dev/null
    aws lambda wait function-updated --function-name "$1"
    aws lambda update-function-configuration --function-name "$1" --handler "$2" \
      --timeout "$3" --environment "$ENV" >/dev/null
    echo "Đã cập nhật $1"
  else
    aws lambda create-function --function-name "$1" --runtime python3.12 \
      --role "$ROLE_ARN" --handler "$2" --timeout "$3" --memory-size 256 \
      --zip-file fileb://build.zip --environment "$ENV" --tags "$TAGS" >/dev/null
    echo "Đã tạo $1"
  fi
  aws lambda wait function-updated --function-name "$1"
}

deploy notes-api  notes_api.handler  15
deploy search-api search_api.handler 15
deploy indexer    indexer.handler    60
