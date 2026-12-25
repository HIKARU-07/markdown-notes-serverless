#!/usr/bin/env bash
# Triển khai backend bằng CloudFormation (chạy trong CloudShell, từ thư mục gốc của repo).
#   bash infra/deploy.sh                      # môi trường chính (tên giống tuần 1-2)
#   SUFFIX=-iac bash infra/deploy.sh          # môi trường thử song song (tên có hậu tố -iac)
# Biến tùy chọn: ALARM_EMAIL=ban@example.com  ALLOWED_ORIGIN=http://...  DEV_ORIGIN=
set -euo pipefail
cd "$(dirname "$0")/.."

export AWS_DEFAULT_REGION=us-east-1
SUFFIX="${SUFFIX:-}"
STACK="markdown-notes-backend${SUFFIX}"
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
ART_BUCKET="markdown-notes-artifacts-25110197-cf"   # chứa gói code Lambda mà CloudFormation tải lên
TAGS=(Project=MarkdownNotes Owner=25110197)

# 1) Bucket chứa artifact (tạo một lần, chạy lại không sao)
if ! aws s3api head-bucket --bucket "$ART_BUCKET" 2>/dev/null; then
  aws s3api create-bucket --bucket "$ART_BUCKET"          # us-east-1 không cần LocationConstraint
  aws s3api put-bucket-tagging --bucket "$ART_BUCKET" \
    --tagging 'TagSet=[{Key=Project,Value=MarkdownNotes},{Key=Owner,Value=25110197}]'
fi

# 2) Kiểm tra template và đóng gói code (zip thư mục backend/lambda, tải lên S3, sửa đường dẫn trong template)
aws cloudformation validate-template --template-body file://infra/backend.yaml >/dev/null
aws cloudformation package --template-file infra/backend.yaml \
  --s3-bucket "$ART_BUCKET" --s3-prefix backend --output-template-file /tmp/backend.packaged.yaml >/dev/null

# 3) Triển khai (tạo mới hoặc cập nhật; không có thay đổi thì bỏ qua)
PARAMS=("NameSuffix=${SUFFIX}")
[ -n "${ALARM_EMAIL:-}" ]     && PARAMS+=("AlarmEmail=${ALARM_EMAIL}")
[ -n "${ALLOWED_ORIGIN:-}" ]  && PARAMS+=("AllowedOrigin=${ALLOWED_ORIGIN}")
[ "${DEV_ORIGIN+set}" = set ] && PARAMS+=("DevOrigin=${DEV_ORIGIN}")
aws cloudformation deploy --template-file /tmp/backend.packaged.yaml --stack-name "$STACK" \
  --parameter-overrides "${PARAMS[@]}" --tags "${TAGS[@]}" --no-fail-on-empty-changeset

aws cloudformation describe-stacks --stack-name "$STACK" \
  --query 'Stacks[0].Outputs[].[OutputKey,OutputValue]' --output table
echo "Account=$ACCOUNT Region=$AWS_DEFAULT_REGION Stack=$STACK $(date '+%F %T')"
