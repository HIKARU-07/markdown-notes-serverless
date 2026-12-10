
# Infrastructure

## 1. Overview

This directory contains Infrastructure as Code (IaC) templates and deployment configurations.

## 2. Planned AWS Resources

| Resource | Service | Purpose |
|---|---|---|
| NotesBucket | Amazon S3 | Store Markdown files |
| MarkdownNotes | DynamoDB | Store note metadata |
| MarkdownInvertedIndex | DynamoDB | Store search index |
| NotesLambda | AWS Lambda | Handle note operations |
| SearchLambda | AWS Lambda | Handle search operations |
| NotesAPI | API Gateway | Expose REST/HTTP APIs |

## 3. Deployment Region

us-east-1

## 4. IAM Configuration

Use the provided LabRole according to AWS Learner Lab requirements.

Do not create IAM users or additional IAM roles.

## 5. IaC Tools

Planned tools:

- AWS CloudFormation
- AWS SAM (if supported by the lab environment)

## 6. Resource Tags

All supported project resources should use:

Project = MarkdownNotes
Owner = 25110197

## 7. Status

Infrastructure templates will be developed during Week 3.

No deployment template is included yet.
