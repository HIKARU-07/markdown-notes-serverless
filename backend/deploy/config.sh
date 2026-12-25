# Cấu hình chung cho các script triển khai (chạy trong AWS CloudShell, region us-east-1)
export AWS_DEFAULT_REGION=us-east-1
export REGION=us-east-1
export ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
export ROLE_ARN="arn:aws:iam::${ACCOUNT}:role/LabRole"   # Learner Lab chỉ cho dùng LabRole
export BUCKET=markdown-notes-serverless-25110197-cf
export NOTES_TABLE=MarkdownNotes
export INDEX_TABLE=MarkdownInvertedIndex
export TAGS="Project=MarkdownNotes,Owner=25110197"
