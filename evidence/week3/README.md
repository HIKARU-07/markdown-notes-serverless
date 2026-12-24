# Week 3 - AWS Evidence

Đây là minh chứng tuần 3 của nhóm em về IaC, giám sát và bảo mật. Account `254459957559`, region `us-east-1`. Giờ trong `stamp` là UTC (giờ Việt Nam = UTC + 7).

| Mã | Nội dung | Tệp | Trạng thái |
|---|---|---|---|
| w3-01 | Danh tính, LabRole, ngân sách đầu buổi | [w3-01.png](../image/w3-01.png) | Thiếu ảnh ngân sách |
| w3-02 | git log theo ngày | — | Chưa |
| w3-03 | pytest 23 passed, cfn-lint (máy B) | [w3-03.png](../image/w3-03.png) | Done |
| w3-04 | validate, package, deploy -iac | [w3-04.png](../image/w3-04.png) | Done |
| w3-05 | Stack backend-iac CREATE_COMPLETE | [w3-05.png](../image/w3-05.png) | Cần chụp lại (trùng w3-04) |
| w3-06 | Outputs và tag | — | Chưa |
| w3-07 | Smoke test 30/30 | — | Chưa có ảnh riêng (kết quả thấy trong w3-11) |
| w3-08 | Deploy no-change, xóa stack | — | Chưa |
| w3-09 | Dựng lại + smoke test | — | Chưa |
| w3-10 | Dashboard | [w3-10a.png](../image/w3-10a.png), [w3-10b.png](../image/w3-10b.png) | Done |
| w3-11 | 9 alarm OK | [w3-11.png](../image/w3-11.png) | Done |
| w3-12 | indexer-errors ALARM | [w3-12.png](../image/w3-12.png) | Done |
| w3-13 | app-errors, api-5xx ALARM | — | Chưa |
| w3-14 | Alarm về OK | — | Chưa |
| w3-15 | Logs Insights | — | Chưa |
| w3-16 | CORS API | — | Chưa |
| w3-17 | CORS bucket, BPA, SSE | — | Chưa |
| w3-18 | Chính sách LabRole | [w3-01.png](../image/w3-01.png) | Done |
| w3-19 | Phân quyền 403/400 | — | Chưa |
| w3-20 | Dung lượng 403, throttle 429 | — | Chưa |
| w3-21 | Website trên S3 | — | Chưa |
| w3-22 | Benchmark /search (throttle nâng tạm 100/200 khi đo) | [w3-22.png](../image/w3-22.png) | Done |
| w3-23 | Ghi chú 200.000 ký tự | — | Chưa |
| w3-24 | Cutover môi trường chính | — | Chưa |
| w3-25 | Ngân sách cuối tuần | — | Chưa |

## Ghi chú

- Nhóm em triển khai môi trường `-iac` ngày 23/12; smoke test 30/30.
- `indexer-errors-iac`: gọi với sự kiện sai cấu trúc lúc 16:35 UTC, kiểm tra thấy ALARM lúc 16:45 UTC.
