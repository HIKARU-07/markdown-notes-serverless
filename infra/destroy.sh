#!/usr/bin/env bash
# Xóa toàn bộ môi trường (SUFFIX=-iac bash infra/destroy.sh). Bucket phải rỗng thì stack mới xóa được.
# CẨN THẬN: không có SUFFIX nghĩa là xóa môi trường CHÍNH (kèm toàn bộ ghi chú).
set -euo pipefail
export AWS_DEFAULT_REGION=us-east-1
SUFFIX="${SUFFIX:-}"
if [ -z "$SUFFIX" ] && [ "${CONFIRM_MAIN:-}" != "yes" ]; then
  echo "Đang nhắm vào môi trường CHÍNH. Chạy lại với CONFIRM_MAIN=yes nếu chắc chắn."; exit 1
fi
for B in "markdown-notes-serverless-25110197-cf${SUFFIX}" "markdown-notes-web-25110197-cf${SUFFIX}"; do
  if aws s3api head-bucket --bucket "$B" 2>/dev/null; then aws s3 rm "s3://$B" --recursive --quiet; fi
done
for S in "markdown-notes-frontend${SUFFIX}" "markdown-notes-backend${SUFFIX}"; do
  if aws cloudformation describe-stacks --stack-name "$S" >/dev/null 2>&1; then
    aws cloudformation delete-stack --stack-name "$S"
    aws cloudformation wait stack-delete-complete --stack-name "$S"
    echo "Đã xóa $S"
  fi
done
echo "Xong $(date '+%F %T')"
