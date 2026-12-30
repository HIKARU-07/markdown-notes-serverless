# Week 3 - AWS Evidence

Minh chứng tuần 3 của nhóm em về IaC, giám sát và bảo mật. Region `us-east-1`. Giờ trong `stamp` là UTC (giờ Việt Nam = UTC + 7).

## Tài khoản AWS

| Tài khoản | Minh chứng |
|---|---|
| `254459957559` (Learner Lab của 25110197) | w3-01, w3-04, w3-10 đến w3-24 |
| `584024438082` (Learner Lab của 25110205) | w3-05 đến w3-09, w3-25 |
| `415360129507` (Sandbox Cloud Foundations của 25110197) | w3-02 |

Đêm 24/12 (khoảng 00:08 ngày 25/12 giờ Việt Nam), Learner Lab của 25110197 bị khóa và không mở lại được. Nhóm triển khai lại từ template trên Learner Lab của 25110205, bucket đổi hậu tố thành `25110205`.

## Danh mục

| Mã | Nội dung | Tệp | Trạng thái |
|---|---|---|---|
| w3-01 | Danh tính, LabRole | [w3-01.png](../image/w3-01.png) | Done |
| w3-02 | git log | [w3-02.png](../image/w3-02.png) | Done |
| w3-03 | pytest 23 passed, cfn-lint (máy B) | [w3-03.png](../image/w3-03.png) | Done |
| w3-04 | validate, package, deploy -iac | [w3-04.png](../image/w3-04.png) | Done |
| w3-05 | Stack backend CREATE_COMPLETE và danh sách tài nguyên | [w3-05.png](../image/w3-05.png) | Done |
| w3-06 | Outputs và tag | [w3-06.png](../image/w3-06.png) | Done |
| w3-07 | Smoke test 30/30 | [w3-07.png](../image/w3-07.png) | Done |
| w3-08 | Deploy no-change, xóa stack | [w3-08-1.png](../image/w3-08-1.png), [w3-08-2.png](../image/w3-08-2.png) | Done |
| w3-09 | Dựng lại (2 phút 5 giây) và smoke test 30/30 | [w3-09-1.png](../image/w3-09-1.png), [w3-09-2.png](../image/w3-09-2.png) | Done |
| w3-10 | Dashboard | [w3-10a.png](../image/w3-10a.png), [w3-10b.png](../image/w3-10b.png) | Done |
| w3-11 | 9 alarm OK | [w3-11.png](../image/w3-11.png) | Done |
| w3-12 | indexer-errors ALARM | [w3-12.png](../image/w3-12.png) | Done |
| w3-13 | app-errors, api-5xx ALARM | [w3-13.png](../image/w3-13.png) | Done |
| w3-14 | Alarm về OK | [w3-14.png](../image/w3-14.png) | Done |
| w3-15 | Logs Insights | [w3-15-1.png](../image/w3-15-1.png), [w3-15-2.png](../image/w3-15-2.png) | Done |
| w3-16 | CORS API | [w3-16.png](../image/w3-16.png) | Done |
| w3-17 | CORS bucket, BPA, SSE | [w3-17.png](../image/w3-17.png) | Done |
| w3-18 | Chính sách LabRole | [w3-18.png](../image/w3-18.png) | Done |
| w3-19 | Phân quyền 403/400 | [w3-19.png](../image/w3-19.png) | Done |
| w3-20 | Dung lượng 403, throttle 429 | [w3-20.png](../image/w3-20.png) | Done |
| w3-21 | Website trên S3 | [w3-21-1.png](../image/w3-21-1.png), [w3-21-2.png](../image/w3-21-2.png), [w3-21-3.png](../image/w3-21-3.png) | Done |
| w3-22 | Benchmark /search (throttle nâng tạm 100/200 khi đo) | [w3-22.png](../image/w3-22.png) | Done |
| w3-23 | Ghi chú khoảng 200.000 ký tự | [w3-23.png](../image/w3-23.png) | Done |
| w3-24 | Cutover môi trường chính | [w3-24-1.png](../image/w3-24-1.png), [w3-24-2.png](../image/w3-24-2.png), [w3-24-3.png](../image/w3-24-3.png), [w3-24-4.png](../image/w3-24-4.png), [w3-24-5.png](../image/w3-24-5.png), [w3-24-6.png](../image/w3-24-6.png) | Done |
| w3-25 | Ngân sách cuối tuần (tài khoản B) | [w3-25.png](../image/w3-25.png) | Done |

## Ghi chú

- Nhóm triển khai môi trường `-iac` ngày 23/12; smoke test 30/30.
- `indexer-errors-iac`: gọi với sự kiện sai cấu trúc lúc 16:35 UTC, kiểm tra thấy ALARM lúc 16:45 UTC.
- w3-25 hiện `$0` do số liệu chi phí của Learner Lab cập nhật trễ.

## Đính chính (bổ sung trong tuần 4)

| Nội dung | Kết quả | Minh chứng |
|---|---|---|
| Kiểm thử nhanh (smoke test) | 30/30 | [w3-07](../image/w3-07.png), [w3-09-2](../image/w3-09-2.png) |
| Cảnh báo CloudWatch | 9 cảnh báo ở trạng thái OK | [w3-11](../image/w3-11.png) |

[w3-02](../image/w3-02.png) được nhóm em chụp git log trên Sandbox Cloud Foundations (415360129507) của 25110197, không phải môi trường triển khai.
