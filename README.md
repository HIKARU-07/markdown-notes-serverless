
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

Xem chi tiết tại [docs/architecture.md](docs/architecture.md).

## 5. Repository Structure

```text
markdown-notes-serverless/
├── README.md
├── docs/
├── evidence/
│   ├── week1/
│   ├── week2/
│   ├── week3/
│   └── week4/
├── worklog/
├── infra/
├── backend/
├── frontend/
├── eval/
└── scripts/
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
- [Week 2 Worklog](worklog/week2.md) · [Evidence](evidence/week2/README.md)
- [Week 3 Worklog](worklog/week3.md) · [Evidence](evidence/week3/README.md)
- [Week 4 Worklog](worklog/week4.md) · [Evidence](evidence/week4/README.md)

## 9. Lộ trình phát triển thành đề tài lớn

**Đề tài lớn:** Personal/Team Knowledge Management System

- **Phase 2:** Semantic search bằng embeddings (pgvector).
- **Phase 3:** Real-time collaboration và access control.
- **Hướng nghiên cứu:** So sánh chất lượng keyword search vs semantic search cho tiếng Việt.

Ràng buộc khi phát triển tiếp: giữ nguyên giới hạn AWS Learner Lab (region, LabRole, giới hạn instance/budget) và tái sử dụng IaC/source code của Phase 1.

## 10. AI Assistance

AI tools (ChatGPT, Claude, Amazon Q Developer...) được dùng để tham khảo, sinh code và debug.
Mọi tài nguyên phải được triển khai và chạy thật trên AWS Learner Lab.
Phần nào có AI hỗ trợ sẽ được ghi rõ trong worklog từng tuần.
Nhóm em phải giải trình được mọi cấu hình/đoạn code khi bảo vệ.
