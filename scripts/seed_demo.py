#!/usr/bin/env python3
"""Nạp dữ liệu demo tiếng Việt (lấy từ eval/dataset.json) vào API. Chỉ dùng thư viện chuẩn.

  python3 scripts/seed_demo.py https://<api-id>.execute-api.us-east-1.amazonaws.com [--user demo]
"""
import argparse
import json
import os
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("api")
ap.add_argument("--user", default="demo")
a = ap.parse_args()
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "eval", "dataset.json")
notes = json.load(open(path, encoding="utf-8"))["notes"]
for n in notes.values():
    body = json.dumps({"userId": a.user, "title": n["title"], "content": n["content"]}).encode()
    req = urllib.request.Request(a.api.rstrip("/") + "/notes", data=body, method="POST",
                                 headers={"Content-Type": "application/json"})
    print(urllib.request.urlopen(req, timeout=30).read().decode())
print(f"Đã nạp {len(notes)} ghi chú cho người dùng '{a.user}'")
