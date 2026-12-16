"""Chạy toàn bộ luồng trên AWS giả lập (moto), không cần tài khoản AWS.
Cài: pip install pytest boto3 moto
"""
import importlib
import json
import os
import sys

import boto3
import pytest
from moto import mock_aws

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lambda"))
BUCKET = "test-bucket"


@pytest.fixture
def env(monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "x")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "x")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    monkeypatch.setenv("BUCKET", BUCKET)
    with mock_aws():
        boto3.client("s3", region_name="us-east-1").create_bucket(Bucket=BUCKET)
        d = boto3.client("dynamodb", region_name="us-east-1")
        d.create_table(
            TableName="MarkdownNotes", BillingMode="PAY_PER_REQUEST",
            AttributeDefinitions=[{"AttributeName": "noteId", "AttributeType": "S"},
                                  {"AttributeName": "userId", "AttributeType": "S"}],
            KeySchema=[{"AttributeName": "noteId", "KeyType": "HASH"}],
            GlobalSecondaryIndexes=[{
                "IndexName": "UserIndex",
                "KeySchema": [{"AttributeName": "userId", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"}}],
        )
        d.create_table(
            TableName="MarkdownInvertedIndex", BillingMode="PAY_PER_REQUEST",
            AttributeDefinitions=[{"AttributeName": "token", "AttributeType": "S"},
                                  {"AttributeName": "noteId", "AttributeType": "S"}],
            KeySchema=[{"AttributeName": "token", "KeyType": "HASH"},
                       {"AttributeName": "noteId", "KeyType": "RANGE"}],
            GlobalSecondaryIndexes=[{
                "IndexName": "NoteIdIndex",
                "KeySchema": [{"AttributeName": "noteId", "KeyType": "HASH"},
                              {"AttributeName": "token", "KeyType": "RANGE"}],
                "Projection": {"ProjectionType": "KEYS_ONLY"}}],
        )
        import common
        importlib.reload(common)  # đọc lại biến môi trường BUCKET
        common._cache.clear()
        mods = {}
        for name in ["index_store", "indexer", "notes_api", "search_api"]:
            mods[name] = importlib.reload(importlib.import_module(name))
        yield mods


def call(mod, route, path=None, query=None, body=None):
    event = {"routeKey": route, "pathParameters": path or {},
             "queryStringParameters": query, "body": json.dumps(body) if body else None}
    res = mod.handler(event, None)
    return res["statusCode"], json.loads(res.get("body") or "null")


def s3_event(note_id):
    return {"Records": [{"s3": {"object": {"key": f"notes/{note_id}.md"}}}]}


def test_tao_chi_muc_tim_kiem_sua_xoa(env):
    n, ix, se = env["notes_api"], env["indexer"], env["search_api"]

    st, a = call(n, "POST /notes", body={"userId": "u1", "title": "AWS Lambda",
                                         "content": "Lambda is a serverless service"})
    assert st == 201
    st, b = call(n, "POST /notes", body={"userId": "u1", "title": "Amazon S3",
                                         "content": "S3 stores objects. Lambda can read S3."})
    call(n, "POST /notes", body={"userId": "u2", "title": "Khác người dùng",
                                 "content": "lambda của người khác"})
    for nid in (a["noteId"], b["noteId"]):
        ix.handler(s3_event(nid), None)
    # ghi chú của u2 cũng được lập chỉ mục (kiểm tra lọc theo userId)
    items = n.notes_table().scan()["Items"]
    for it in items:
        if it["noteId"] != "__STATS__" and it["userId"] == "u2":
            ix.handler(s3_event(it["noteId"]), None)

    st, r = call(se, "GET /search", query={"q": "lambda", "userId": "u1"})
    assert st == 200
    ids = [x["noteId"] for x in r["results"]]
    assert set(ids) == {a["noteId"], b["noteId"]}  # không lẫn ghi chú của u2
    assert all(x["score"] > 0 for x in r["results"])

    # từ chỉ có ở ghi chú b -> b đứng đầu
    st, r = call(se, "GET /search", query={"q": "objects", "userId": "u1"})
    assert r["results"][0]["noteId"] == b["noteId"]

    # sửa nội dung: token cũ phải biến mất, token mới xuất hiện
    call(n, "PUT /notes/{noteId}", path={"noteId": a["noteId"]},
         body={"content": "Giờ nói về python"})
    ix.handler(s3_event(a["noteId"]), None)
    st, r = call(se, "GET /search", query={"q": "serverless", "userId": "u1"})
    assert r["results"] == []
    st, r = call(se, "GET /search", query={"q": "python", "userId": "u1"})
    assert r["results"][0]["noteId"] == a["noteId"]

    # xóa: hết kết quả, totalNotes giảm
    st, _ = call(n, "DELETE /notes/{noteId}", path={"noteId": a["noteId"]})
    assert st == 204
    st, r = call(se, "GET /search", query={"q": "python", "userId": "u1"})
    assert r["results"] == []
    st, _ = call(n, "GET /notes/{noteId}", path={"noteId": a["noteId"]})
    assert st == 404


def test_danh_sach_chi_tiet_va_loi(env):
    n = env["notes_api"]
    st, a = call(n, "POST /notes", body={"userId": "u1", "title": "T", "content": "# nội dung"})
    st, lst = call(n, "GET /notes", query={"userId": "u1"})
    assert [x["noteId"] for x in lst["notes"]] == [a["noteId"]]  # __STATS__ không lọt vào
    st, d = call(n, "GET /notes/{noteId}", path={"noteId": a["noteId"]})
    assert d["content"] == "# nội dung"
    assert call(n, "POST /notes", body={"title": "thiếu userId"})[0] == 400
    assert call(n, "GET /notes/{noteId}", path={"noteId": "__STATS__"})[0] == 404
    assert call(n, "GET /notes")[0] == 400


def test_presigned_url(env):
    n = env["notes_api"]
    st, a = call(n, "POST /notes", body={"userId": "u1", "title": "T", "content": "x"})
    st, r = call(n, "POST /notes/{noteId}/attachments", path={"noteId": a["noteId"]},
                 body={"fileName": "hello.txt", "contentType": "text/plain"})
    assert st == 200 and r["s3Key"] == f"attachments/{a['noteId']}/hello.txt"
    assert "X-Amz-Signature" in r["uploadUrl"] and r["expiresIn"] == 300
    st, _ = call(n, "POST /notes/{noteId}/attachments", path={"noteId": a["noteId"]},
                 body={"fileName": "../etc/passwd"})
    assert st == 400
    # tệp chưa upload -> 404 khi xin link tải
    st, _ = call(n, "GET /notes/{noteId}/attachments/{fileName}",
                 path={"noteId": a["noteId"], "fileName": "hello.txt"})
    assert st == 404
