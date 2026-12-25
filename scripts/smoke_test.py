#!/usr/bin/env python3
"""Kiểm thử đầu-cuối trên API thật. Chỉ dùng thư viện chuẩn (chạy được ngay trong CloudShell).

  python3 scripts/smoke_test.py https://<api-id>.execute-api.us-east-1.amazonaws.com \
      --origin http://markdown-notes-web-25110197-cf.s3-website-us-east-1.amazonaws.com

Mỗi lần chạy dùng userId và từ khóa ngẫu nhiên nên không đụng dữ liệu cũ, và tự xóa ghi chú khi xong.
Thoát với mã 1 nếu có mục FAIL. Chụp màn hình kết quả (kèm Account ID/Region/giờ bằng hàm stamp) làm minh chứng.
"""
import argparse
import json
import statistics
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import uuid

RESULTS, LATENCY = [], []


def http(method, url, body=None, headers=None):
    data = None
    hdrs = dict(headers or {})
    if isinstance(body, (dict, list)):
        data, hdrs = json.dumps(body).encode(), {"Content-Type": "application/json", **hdrs}
    elif isinstance(body, bytes):
        data = body
    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status, raw, rh = r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        status, raw, rh = e.code, e.read(), dict(e.headers)
    LATENCY.append((time.perf_counter() - t0) * 1000)
    try:
        js = json.loads(raw) if raw else None
    except ValueError:
        js = None
    return status, js, raw, {k.lower(): v for k, v in rh.items()}


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  -> {detail}" if detail and not ok else ""))


def wait_for(fn, seconds):
    end = time.time() + seconds
    while time.time() < end:
        v = fn()
        if v:
            return v
        time.sleep(1.5)
    return fn()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("api")
    ap.add_argument("--origin", default="http://localhost:8080", help="Origin được phép (kiểm tra CORS)")
    ap.add_argument("--wait", type=int, default=25, help="Số giây tối đa chờ chỉ mục cập nhật")
    a = ap.parse_args()
    api = a.api.rstrip("/")
    run = uuid.uuid4().hex[:8]
    u1, u2 = f"smoke-{run}", f"smoke-other-{run}"
    marker, marker2 = f"kiemthu{run}", f"thaydoi{run}"
    created = []

    def search(q, user=u1):
        s, js, *_ = http("GET", f"{api}/search?q={urllib.parse.quote(q)}&userId={urllib.parse.quote(user)}")
        return js["results"] if s == 200 and js else None

    try:
        # 1. Tạo ghi chú tiếng Việt có dấu
        title = "Điện toán đám mây"
        s, js, *_ = http("POST", f"{api}/notes", {"userId": u1, "title": title,
                         "content": f"Dịch vụ không máy chủ {marker} chạy theo sự kiện", "tags": ["aws"]})
        check("POST /notes -> 201", s == 201 and js and js.get("noteId"), f"{s} {js}")
        nid = js["noteId"]; created.append((nid, u1))

        # 2. Chỉ mục tự cập nhật (S3 -> indexer) rồi tìm thấy, điểm > 0
        found = wait_for(lambda: [r for r in (search(marker) or []) if r["noteId"] == nid], a.wait)
        check("Tìm theo từ khóa riêng sau khi lưu (chỉ mục bất đồng bộ)", found and found[0]["score"] > 0, found)
        check("Tìm theo cụm có dấu: bigram 'đám mây'", any(r["noteId"] == nid for r in (search("đám mây") or [])))
        nfd = unicodedata.normalize("NFD", "đám mây")
        check("Truy vấn dạng NFD (dấu rời) vẫn khớp", any(r["noteId"] == nid for r in (search(nfd) or [])))
        check("Người dùng khác không thấy ghi chú", search(marker, u2) == [])

        # 3. Danh sách, chi tiết, phân quyền
        s, js, *_ = http("GET", f"{api}/notes?userId={u1}")
        check("GET /notes có ghi chú vừa tạo", s == 200 and any(n["noteId"] == nid for n in js["notes"]))
        s, js, *_ = http("GET", f"{api}/notes/{nid}?userId={u1}")
        check("GET /notes/{id} trả đúng nội dung", s == 200 and marker in js["content"] and js["title"] == title)
        check("GET sai chủ -> 403", http("GET", f"{api}/notes/{nid}?userId={u2}")[0] == 403)
        check("GET thiếu userId -> 400", http("GET", f"{api}/notes/{nid}")[0] == 400)
        check("PUT sai chủ -> 403", http("PUT", f"{api}/notes/{nid}?userId={u2}", {"title": "hack"})[0] == 403)
        check("DELETE sai chủ -> 403", http("DELETE", f"{api}/notes/{nid}?userId={u2}")[0] == 403)
        check("GET id không tồn tại -> 404", http("GET", f"{api}/notes/note-khongco?userId={u1}")[0] == 404)
        check("POST thiếu title -> 400", http("POST", f"{api}/notes", {"userId": u1, "content": "x"})[0] == 400)
        check("Từ khóa quá dài -> 400", http("GET", f"{api}/search?q={'a' * 201}&userId={u1}")[0] == 400)

        # 4. Sửa -> chỉ mục cập nhật lại: từ cũ biến mất, từ mới xuất hiện
        s, *_ = http("PUT", f"{api}/notes/{nid}?userId={u1}", {"content": f"Nội dung mới {marker2}"})
        check("PUT /notes/{id} -> 200", s == 200)
        new = wait_for(lambda: any(r["noteId"] == nid for r in (search(marker2) or [])), a.wait)
        check("Từ mới tìm thấy sau khi sửa", new)
        old = wait_for(lambda: not any(r["noteId"] == nid for r in (search(marker) or [])), a.wait)
        check("Từ cũ không còn trong kết quả sau khi sửa", old)

        # 5. Tệp đính kèm bằng presigned URL (giới hạn dung lượng được ký vào URL)
        payload = b"xin chao attachment"
        s, js, *_ = http("POST", f"{api}/notes/{nid}/attachments?userId={u1}",
                         {"fileName": "hello.txt", "contentType": "text/plain", "size": len(payload)})
        check("POST attachments (kèm size) -> 200", s == 200 and js and "uploadUrl" in js, f"{s} {js}")
        check("POST attachments thiếu size -> 400",
              http("POST", f"{api}/notes/{nid}/attachments?userId={u1}", {"fileName": "x.txt"})[0] == 400)
        check("fileName '../etc/passwd' -> 400",
              http("POST", f"{api}/notes/{nid}/attachments?userId={u1}", {"fileName": "../etc/passwd", "size": 1})[0] == 400)
        s2, *_ = http("PUT", js["uploadUrl"], payload, {"Content-Type": "text/plain"})
        check("PUT tệp lên S3 bằng presigned URL -> 200", s2 == 200, s2)
        up_url = js["uploadUrl"]
        s, js, *_ = http("GET", f"{api}/notes/{nid}/attachments?userId={u1}")
        check("GET danh sách tệp đính kèm", s == 200 and [f["fileName"] for f in js["attachments"]] == ["hello.txt"], js)
        s, js, *_ = http("GET", f"{api}/notes/{nid}/attachments/hello.txt?userId={u1}")
        got = http("GET", js["downloadUrl"])[2] if s == 200 else b""
        check("Tải tệp về đúng nội dung", got == payload)
        check("Tải tệp sai chủ -> 403", http("GET", f"{api}/notes/{nid}/attachments/hello.txt?userId={u2}")[0] == 403)
        # Đặt cuối nhóm vì nếu S3 lỡ chấp nhận thì tệp bị ghi đè
        s3, *_ = http("PUT", up_url, payload + b"!!", {"Content-Type": "text/plain"})
        check("PUT tệp sai dung lượng đã khai báo bị S3 từ chối (403)", s3 == 403, s3)

        # 6. CORS: origin hợp lệ được cho phép, origin lạ thì không
        s, _, _, h = http("OPTIONS", f"{api}/notes?userId={u1}", headers={
            "Origin": a.origin, "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"})
        check("CORS: origin hợp lệ được phép", h.get("access-control-allow-origin") == a.origin, h.get("access-control-allow-origin"))
        s, _, _, h = http("OPTIONS", f"{api}/notes?userId={u1}", headers={
            "Origin": "https://evil.example.com", "Access-Control-Request-Method": "POST"})
        check("CORS: origin lạ không được phép", h.get("access-control-allow-origin") not in ("*", "https://evil.example.com"),
              h.get("access-control-allow-origin"))

        # 7. Xóa: bản ghi, chỉ mục, tệp đều sạch
        check("DELETE /notes/{id} -> 204", http("DELETE", f"{api}/notes/{nid}?userId={u1}")[0] == 204)
        created.clear()
        check("Sau khi xóa: GET -> 404", http("GET", f"{api}/notes/{nid}?userId={u1}")[0] == 404)
        check("Sau khi xóa: tìm kiếm không còn", search(marker2) == [])
    finally:
        for nid, u in created:  # dọn nếu bị lỗi giữa chừng
            http("DELETE", f"{api}/notes/{nid}?userId={u}")

    ok = sum(1 for _, p, _ in RESULTS if p)
    print(f"\nKết quả: {ok}/{len(RESULTS)} đạt | {len(LATENCY)} request | "
          f"độ trễ trung vị {statistics.median(LATENCY):.0f} ms, lớn nhất {max(LATENCY):.0f} ms")
    sys.exit(0 if ok == len(RESULTS) else 1)


if __name__ == "__main__":
    main()
