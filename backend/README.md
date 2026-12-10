
# Backend

## 1. Overview

The backend provides business logic for Markdown Notes Application.

The backend is designed to run using AWS Lambda.

## 2. Planned Technology

- Runtime: Python 3.12 (proposed)
- AWS Lambda
- Amazon API Gateway
- Amazon S3
- Amazon DynamoDB
- CloudWatch

## 3. Project Structure

```text
backend/
│
├── functions/
│   ├── create_note/
│   ├── get_notes/
│   ├── update_note/
│   ├── delete_note/
│   └── search_notes/
│
├── shared/
│   ├── s3_service.py
│   ├── dynamodb_service.py
│   └── index_builder.py
│
├── requirements.txt
└── README.md
```

## 4. Main Functions

### Notes Management

- Create Note
- Get Notes
- Get Note Detail
- Update Note
- Delete Note

### Search

- Normalize text.
- Tokenize note content.
- Build Inverted Index.
- Calculate TF-IDF.
- Rank search results.

## 5. Data Storage

Amazon S3:
- Markdown content.
- File attachments.

Amazon DynamoDB:
- Note metadata.
- Inverted Index.

## 6. Development Status

Backend implementation is planned for Week 2.
