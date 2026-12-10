
# Markdown Notes Serverless

A serverless Markdown Notes Application with self-built full-text search using an Inverted Index and TF-IDF ranking.

## 1. Project Information

- Course: Cloud Computing
- Semester: HK1 2026-2027
- Topic: Markdown Notes Application with Self-Built Full-Text Search
- Group: Serverless
- Supervisor: Huỳnh Xuân Phụng

## 2. Team Members

| Student ID | Role |
|---|---|
| 25110197 | Team Leader |
| 25110205 | Member |

## 3. Project Description

This project develops a web-based Markdown note-taking application.

Main features:

- Create, read, update and delete notes.
- Store Markdown files and attachments.
- Build a self-implemented Inverted Index.
- Search notes using TF-IDF ranking.
- Display relevant search results.

## 4. AWS Architecture

| AWS Service | Purpose |
|---|---|
| API Gateway | API management |
| Lambda | Serverless backend |
| DynamoDB | Metadata and search index |
| S3 | Object storage |
| CloudWatch | Monitoring |

Region: us-east-1

## 5. Repository Structure

```text
markdown-notes-serverless/
├── README.md
├── docs/
├── evidence/
│   └── week1/
├── worklog/
├── infra/
├── backend/
└── frontend/
```

## 6. Development Roadmap

### Week 1
- Study AWS services.
- Design system architecture.
- Prepare AWS environment.

### Week 2
- Implement CRUD APIs.
- Integrate S3 and DynamoDB.
- Develop basic Inverted Index.

### Week 3
- Integrate the system.
- Improve security.
- Monitoring and IaC.

### Week 4
- Testing.
- Cost optimization.
- Documentation and demonstration.

## 7. Constraints

- AWS Regions: us-east-1 / us-west-2.
- Use Learner Lab LabRole.
- No OpenSearch.
- Follow AWS Learner Lab resource and budget limits.
- Tag resources with Project and Owner.

## 8. Documentation

- [Architecture](docs/architecture.md)
- [Data Model](docs/data-model.md)
- [API Specification](docs/api-spec.md)
- [Week 1 Worklog](worklog/week1.md)
- [Week 1 Evidence](evidence/week1/README.md)

## 9. AI Assistance

AI tools may be used for learning, reference, code generation and debugging.

All generated code and configurations must be reviewed and understood by the team.
