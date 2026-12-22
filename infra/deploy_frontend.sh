#!/usr/bin/env bash
# Triển khai trang web: dựng bucket website (frontend.yaml), sinh config.js từ API URL, đồng bộ file lên S3.
# Thứ tự: chạy bash infra/deploy_frontend.sh (lần 1, tạo bucket) -> bash infra/deploy.sh -> chạy lại lệnh này (đưa config.js lên).
set -euo pipefail
cd "$(dirname "$0")/.."
export AWS_DEFAULT_REGION=us-east-1
SUFFIX="${SUFFIX:-}"
WEB_STACK="markdown-notes-frontend${SUFFIX}"
API_STACK="markdown-notes-backend${SUFFIX}"
TAGS=(Project=MarkdownNotes Owner=25110197)

aws cloudformation validate-template --template-body file://infra/frontend.yaml >/dev/null
aws cloudformation deploy --template-file infra/frontend.yaml --stack-name "$WEB_STACK" \
  --parameter-overrides "NameSuffix=${SUFFIX}" --tags "${TAGS[@]}" --no-fail-on-empty-changeset
WEB_BUCKET=$(aws cloudformation describe-stacks --stack-name "$WEB_STACK" \
  --query "Stacks[0].Outputs[?OutputKey=='WebBucketName'].OutputValue" --output text)
WEB_URL=$(aws cloudformation describe-stacks --stack-name "$WEB_STACK" \
  --query "Stacks[0].Outputs[?OutputKey=='WebsiteUrl'].OutputValue" --output text)

API_URL=$(aws cloudformation describe-stacks --stack-name "$API_STACK" \
  --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" --output text 2>/dev/null || true)
if [ -n "$API_URL" ] && [ "$API_URL" != "None" ]; then
  printf 'window.APP_CONFIG = { apiUrl: "%s" };\n' "$API_URL" > /tmp/config.js
  aws s3 cp /tmp/config.js "s3://${WEB_BUCKET}/config.js" --content-type "application/javascript" \
    --cache-control "no-cache"
else
  echo "Chưa có backend stack: bỏ qua config.js (chạy lại lệnh này sau khi deploy backend)."
fi
aws s3 sync frontend/ "s3://${WEB_BUCKET}/" --delete \
  --exclude "README.md" --exclude "config.example.js" --exclude "config.js" --cache-control "no-cache"
echo "Website: $WEB_URL   ($(date '+%F %T'))"
