#!/usr/bin/env bash
# Tạo API Gateway HTTP API và nối các route vào Lambda. CHỈ CHẠY MỘT LẦN
# (chạy lại sẽ tạo thêm API mới). Cập nhật code sau này chỉ cần chạy 01_lambda.sh.
set -euo pipefail
source "$(dirname "$0")/config.sh"

API_ID=$(aws apigatewayv2 create-api --name markdown-notes-api --protocol-type HTTP \
  --cors-configuration '{"AllowOrigins":["*"],"AllowMethods":["GET","POST","PUT","DELETE","OPTIONS"],"AllowHeaders":["content-type"]}' \
  --tags "$TAGS" --query ApiId --output text)

integration() {  # $1=tên hàm -> in ra IntegrationId
  local ARN
  ARN=$(aws lambda get-function --function-name "$1" --query Configuration.FunctionArn --output text)
  aws apigatewayv2 create-integration --api-id "$API_ID" --integration-type AWS_PROXY \
    --integration-uri "$ARN" --payload-format-version 2.0 --query IntegrationId --output text
}

NOTES_INT=$(integration notes-api)
SEARCH_INT=$(integration search-api)

for r in "POST /notes" "GET /notes" "GET /notes/{noteId}" "PUT /notes/{noteId}" \
         "DELETE /notes/{noteId}" "POST /notes/{noteId}/attachments" \
         "GET /notes/{noteId}/attachments/{fileName}"; do
  aws apigatewayv2 create-route --api-id "$API_ID" --route-key "$r" --target "integrations/$NOTES_INT" >/dev/null
done
aws apigatewayv2 create-route --api-id "$API_ID" --route-key "GET /search" --target "integrations/$SEARCH_INT" >/dev/null

# API Gateway phải được phép gọi Lambda
for fn in notes-api search-api; do
  aws lambda add-permission --function-name "$fn" --statement-id apigw-invoke \
    --action lambda:InvokeFunction --principal apigateway.amazonaws.com \
    --source-arn "arn:aws:execute-api:${REGION}:${ACCOUNT}:${API_ID}/*/*" >/dev/null
done

aws apigatewayv2 create-stage --api-id "$API_ID" --stage-name '$default' --auto-deploy >/dev/null
echo "API_URL=https://${API_ID}.execute-api.${REGION}.amazonaws.com"
