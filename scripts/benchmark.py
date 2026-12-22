#!/usr/bin/env python3
"""Đo hiệu năng GET /search và độ trễ lập chỉ mục. Chỉ dùng thư viện chuẩn.

  python3 scripts/benchmark.py https://<api-id>.execute-api.us-east-1.amazonaws.com \
      --notes 40 --requests 200 --concurrency 5 --csv evidence/week3/benchmark.csv

Các bước: (1) tạo N ghi chú tiếng Việt, (2) đo thời gian từ lúc lưu đến lúc tìm thấy (index lag),
(3) gọi /search nhiều lần với nhiều từ khóa, báo p50/p95/p99, (4) xóa dữ liệu đo (trừ khi --keep).
Request đầu tiên sau lúc nghỉ là "cold start", ghi riêng. Giữ số request nhỏ để không tốn ngân sách lab.
"""
import argparse
import csv
import json
import random
import statistics
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor

WORDS = ("điện toán đám mây máy chủ ảo lưu trữ đối tượng cơ sở dữ liệu khóa phân vùng chỉ mục ngược "
         "tìm kiếm xếp hạng kết quả từ khóa ghi chú tệp đính kèm giám sát cảnh báo nhật ký bảo mật quyền truy cập "
         "chi phí ngân sách tối ưu triển khai hạ tầng mã nguồn kiểm thử tự động sự kiện hàm không máy chủ").split()
QUERIES = ["đám mây", "cơ sở dữ liệu", "tìm kiếm", "không máy chủ", "chỉ mục", "cảnh báo", "chi phí", "lưu trữ"]


def call(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json"} if data else {})
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status, raw = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    ms = (time.perf_counter() - t0) * 1000
    return status, (json.loads(raw) if raw else None), ms


def pct(vals, p):
    vals = sorted(vals)
    return vals[min(len(vals) - 1, int(round(p / 100 * (len(vals) - 1))))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("api")
    ap.add_argument("--notes", type=int, default=40)
    ap.add_argument("--words", type=int, default=300, help="Số từ mỗi ghi chú")
    ap.add_argument("--requests", type=int, default=200)
    ap.add_argument("--concurrency", type=int, default=5)
    ap.add_argument("--lag-samples", type=int, default=5)
    ap.add_argument("--csv", default="benchmark.csv")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    api, user = a.api.rstrip("/"), f"bench-{uuid.uuid4().hex[:8]}"
    rnd = random.Random(42)
    ids, rows = [], []
    try:
        # (1) Tạo dữ liệu
        t0 = time.time()
        for i in range(a.notes):
            text = " ".join(rnd.choice(WORDS) for _ in range(a.words))
            s, js, _ = call("POST", f"{api}/notes", {"userId": user, "title": f"Ghi chú đo {i}", "content": text})
            assert s == 201, (s, js)
            ids.append(js["noteId"])
        print(f"Đã tạo {a.notes} ghi chú x {a.words} từ trong {time.time() - t0:.1f}s")

        # (2) Index lag: lưu -> tìm thấy
        lags = []
        for i in range(a.lag_samples):
            marker = f"lag{uuid.uuid4().hex[:10]}"
            t0 = time.time()
            s, js, _ = call("POST", f"{api}/notes", {"userId": user, "title": "lag", "content": marker})
            ids.append(js["noteId"])
            while time.time() - t0 < 60:
                s, r, _ = call("GET", f"{api}/search?q={marker}&userId={user}")
                if s == 200 and r["results"]:
                    lags.append(time.time() - t0)
                    break
                time.sleep(0.3)
            else:
                lags.append(float("nan"))
        ok_lags = [x for x in lags if x == x]
        print(f"Index lag (giây) từng mẫu: {[round(x, 2) for x in lags]}")
        if ok_lags:
            print(f"  trung vị {statistics.median(ok_lags):.2f}s, lớn nhất {max(ok_lags):.2f}s")
        time.sleep(1)

        # (3) Đo /search: request đầu = cold/warm tùy hàm đã nghỉ bao lâu
        lat, errors, lock = [], [0], threading.Lock()
        first_ms = call("GET", f"{api}/search?q={urllib.parse.quote(QUERIES[0])}&userId={user}")[2]

        def one(i):
            q = QUERIES[i % len(QUERIES)]
            s, js, ms = call("GET", f"{api}/search?q={urllib.parse.quote(q)}&userId={user}")
            with lock:
                lat.append(ms)
                if s != 200:
                    errors[0] += 1
                rows.append([i, q, s, round(ms, 1), len(js["results"]) if s == 200 else ""])
        t0 = time.time()
        with ThreadPoolExecutor(a.concurrency) as ex:
            list(ex.map(one, range(a.requests)))
        dur = time.time() - t0
        print(f"\n/search: {a.requests} request, song song {a.concurrency}, {dur:.1f}s ({a.requests / dur:.1f} req/s), lỗi: {errors[0]}")
        print(f"  request đầu tiên: {first_ms:.0f} ms")
        print(f"  p50 {pct(lat, 50):.0f} ms | p95 {pct(lat, 95):.0f} ms | p99 {pct(lat, 99):.0f} ms | max {max(lat):.0f} ms")
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["i", "query", "status", "latency_ms", "results"])
            w.writerows(sorted(rows))
        print(f"Đã ghi {a.csv}")
    finally:
        if not a.keep:
            for nid in ids:
                call("DELETE", f"{api}/notes/{nid}?userId={user}")
            print(f"Đã xóa {len(ids)} ghi chú đo")


if __name__ == "__main__":
    main()
