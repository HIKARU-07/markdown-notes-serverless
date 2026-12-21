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
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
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
    call(n, "PUT /notes/{noteId}", path={"noteId": a["noteId"]}, query={"userId": "u1"},
         body={"content": "Giờ nói về python"})
    ix.handler(s3_event(a["noteId"]), None)
    st, r = call(se, "GET /search", query={"q": "serverless", "userId": "u1"})
    assert r["results"] == []
    st, r = call(se, "GET /search", query={"q": "python", "userId": "u1"})
    assert r["results"][0]["noteId"] == a["noteId"]

    # xóa: hết kết quả, totalNotes giảm
    st, _ = call(n, "DELETE /notes/{noteId}", path={"noteId": a["noteId"]}, query={"userId": "u1"})
    assert st == 204
    st, r = call(se, "GET /search", query={"q": "python", "userId": "u1"})
    assert r["results"] == []
    st, _ = call(n, "GET /notes/{noteId}", path={"noteId": a["noteId"]}, query={"userId": "u1"})
    assert st == 404


def test_danh_sach_chi_tiet_va_loi(env):
    n = env["notes_api"]
    st, a = call(n, "POST /notes", body={"userId": "u1", "title": "T", "content": "# nội dung"})
    st, lst = call(n, "GET /notes", query={"userId": "u1"})
    assert [x["noteId"] for x in lst["notes"]] == [a["noteId"]]  # __STATS__ không lọt vào
    st, d = call(n, "GET /notes/{noteId}", path={"noteId": a["noteId"]}, query={"userId": "u1"})
    assert d["content"] == "# nội dung"
    assert call(n, "POST /notes", body={"title": "thiếu userId"})[0] == 400
    assert call(n, "GET /notes/{noteId}", path={"noteId": "__STATS__"})[0] == 404
    assert call(n, "GET /notes")[0] == 400


def test_presigned_url(env):
    n = env["notes_api"]
    st, a = call(n, "POST /notes", body={"userId": "u1", "title": "T", "content": "x"})
    p, q = {"noteId": a["noteId"]}, {"userId": "u1"}
    st, r = call(n, "POST /notes/{noteId}/attachments", path=p, query=q,
                 body={"fileName": "hello.txt", "contentType": "text/plain", "size": 9})
    assert st == 200 and r["s3Key"] == f"attachments/{a['noteId']}/hello.txt"
    assert "X-Amz-Signature" in r["uploadUrl"] and r["expiresIn"] == 300
    assert call(n, "POST /notes/{noteId}/attachments", path=p, query=q,
                body={"fileName": "../etc/passwd", "size": 9})[0] == 400
    # thiếu size / size quá lớn / size không phải số nguyên -> 400
    for bad in (None, 0, 10 * 1024 * 1024 + 1, "9", True):
        body = {"fileName": "a.txt"} if bad is None else {"fileName": "a.txt", "size": bad}
        assert call(n, "POST /notes/{noteId}/attachments", path=p, query=q, body=body)[0] == 400
    # tệp chưa upload -> 404 khi xin link tải
    fp = {**p, "fileName": "hello.txt"}
    assert call(n, "GET /notes/{noteId}/attachments/{fileName}", path=fp, query=q)[0] == 404


def test_tep_dinh_kem_liet_ke_tai_xoa(env):
    n = env["notes_api"]
    st, a = call(n, "POST /notes", body={"userId": "u1", "title": "T", "content": "x"})
    p, q = {"noteId": a["noteId"]}, {"userId": "u1"}
    n.s3().put_object(Bucket=BUCKET, Key=f"attachments/{a['noteId']}/hello.txt", Body=b"xin chao")
    st, r = call(n, "GET /notes/{noteId}/attachments", path=p, query=q)
    assert st == 200 and [f["fileName"] for f in r["attachments"]] == ["hello.txt"]
    assert r["attachments"][0]["size"] == 8
    fp = {**p, "fileName": "hello.txt"}
    st, r = call(n, "GET /notes/{noteId}/attachments/{fileName}", path=fp, query=q)
    assert st == 200 and "attachment" in r["downloadUrl"]  # ép tải về
    assert call(n, "DELETE /notes/{noteId}/attachments/{fileName}", path=fp, query=q)[0] == 204
    assert call(n, "GET /notes/{noteId}/attachments", path=p, query=q)[1]["attachments"] == []
    assert call(n, "DELETE /notes/{noteId}/attachments/{fileName}", path=fp, query=q)[0] == 404


def test_phan_quyen_theo_chu_ghi_chu(env):
    n = env["notes_api"]
    st, a = call(n, "POST /notes", body={"userId": "u1", "title": "Riêng tư", "content": "bí mật"})
    p = {"noteId": a["noteId"]}
    routes = [
        ("GET /notes/{noteId}", p, None),
        ("PUT /notes/{noteId}", p, {"title": "hack"}),
        ("DELETE /notes/{noteId}", p, None),
        ("GET /notes/{noteId}/attachments", p, None),
        ("POST /notes/{noteId}/attachments", p, {"fileName": "a.txt", "size": 1}),
        ("GET /notes/{noteId}/attachments/{fileName}", {**p, "fileName": "a.txt"}, None),
        ("DELETE /notes/{noteId}/attachments/{fileName}", {**p, "fileName": "a.txt"}, None),
    ]
    for route, path, body in routes:
        assert call(n, route, path=path, query={"userId": "u2"}, body=body)[0] == 403, route
        assert call(n, route, path=path, body=body)[0] == 400, route  # thiếu userId
    # sau các lần bị từ chối, ghi chú vẫn nguyên vẹn
    st, d = call(n, "GET /notes/{noteId}", path=p, query={"userId": "u1"})
    assert st == 200 and d["title"] == "Riêng tư" and d["content"] == "bí mật"


def test_tao_ghi_chu_loi_s3_thi_hoan_tac(env, monkeypatch):
    n = env["notes_api"]

    def hong(*a, **k):
        raise RuntimeError("S3 hỏng")
    monkeypatch.setattr(n, "write_content", hong)
    st, _ = call(n, "POST /notes", body={"userId": "u1", "title": "T", "content": "x"})
    assert st == 500
    assert call(n, "GET /notes", query={"userId": "u1"})[1]["notes"] == []  # không còn bản ghi mồ côi
    stats = n.notes_table().get_item(Key={"noteId": "__STATS__"})["Item"]
    assert stats["totalNotes"] == 0  # bộ đếm không lệch


def test_xoa_dong_thoi_khong_tru_bo_dem_hai_lan(env, monkeypatch):
    n = env["notes_api"]
    call(n, "POST /notes", body={"userId": "u1", "title": "A", "content": "x"})
    st, b = call(n, "POST /notes", body={"userId": "u1", "title": "B", "content": "y"})
    stale = n.get_item(b["noteId"])
    p, q = {"noteId": b["noteId"]}, {"userId": "u1"}
    assert call(n, "DELETE /notes/{noteId}", path=p, query=q)[0] == 204
    # yêu cầu xóa thứ hai đọc phải bản ghi cũ (giả lập chạy đồng thời) -> giao dịch có điều kiện chặn lại
    monkeypatch.setattr(n, "get_item", lambda _id: stale)
    assert call(n, "DELETE /notes/{noteId}", path=p, query=q)[0] == 404
    stats = n.notes_table().get_item(Key={"noteId": "__STATS__"})["Item"]
    assert stats["totalNotes"] == 1  # chỉ còn ghi chú A


def test_sua_tags_va_title_sai_kieu(env):
    n = env["notes_api"]
    st, a = call(n, "POST /notes", body={"userId": "u1", "title": "T", "content": "x"})
    p, q = {"noteId": a["noteId"]}, {"userId": "u1"}
    assert call(n, "PUT /notes/{noteId}", path=p, query=q, body={"title": None})[0] == 400
    assert call(n, "PUT /notes/{noteId}", path=p, query=q, body={"tags": "aws"})[0] == 400
    assert call(n, "PUT /notes/{noteId}", path=p, query=q, body={"tags": ["aws", "lab"]})[0] == 200
    assert call(n, "GET /notes/{noteId}", path=p, query=q)[1]["tags"] == ["aws", "lab"]


def test_loi_bat_ngo_tra_500_va_ghi_log(env, monkeypatch, capsys):
    n = env["notes_api"]
    st, a = call(n, "POST /notes", body={"userId": "u1", "title": "T", "content": "x"})
    n.s3().delete_object(Bucket=BUCKET, Key=f"notes/{a['noteId']}.md")  # mất file -> GET lỗi
    capsys.readouterr()
    st, body = call(n, "GET /notes/{noteId}", path={"noteId": a["noteId"]}, query={"userId": "u1"})
    assert st == 500 and body == {"message": "Lỗi máy chủ"}
    out = capsys.readouterr().out
    assert '"level": "ERROR"' in out and "NoSuchKey" in out  # metric filter dựa vào dòng này


def test_tim_kiem_gioi_han_va_loc_theo_dot(env, monkeypatch):
    n, ix, se = env["notes_api"], env["indexer"], env["search_api"]
    assert call(se, "GET /search", query={"q": "a" * 201, "userId": "u1"})[0] == 400
    assert call(se, "GET /search", query={"q": " ".join(f"tu{i}" for i in range(20)), "userId": "u1"})[0] == 400
    assert call(se, "GET /search", query={"q": "!!!", "userId": "u1"}) == (200, {"keyword": "!!!", "results": []})
    # u2 có nhiều ghi chú điểm cao hơn; kết quả của u1 vẫn phải tìm ra dù nằm sau nhiều đợt tải
    monkeypatch.setattr(se, "BATCH", 2)
    for i in range(5):
        _, x = call(n, "POST /notes", body={"userId": "u2", "title": "khác", "content": "lambda " * 10})
        ix.handler(s3_event(x["noteId"]), None)
    _, mine = call(n, "POST /notes", body={"userId": "u1", "title": "của tôi", "content": "lambda"})
    ix.handler(s3_event(mine["noteId"]), None)
    st, r = call(se, "GET /search", query={"q": "lambda", "userId": "u1"})
    assert [x["noteId"] for x in r["results"]] == [mine["noteId"]]


def test_indexer_khong_dung_lai_chi_muc_ma(env):
    n, ix = env["notes_api"], env["indexer"]
    _, a = call(n, "POST /notes", body={"userId": "u1", "title": "T", "content": "lambda"})
    nid = a["noteId"]
    # ghi chú bị xóa đúng lúc indexer đang chạy: giả lập bằng cách xóa ngay sau khi indexer đọc xong S3
    real_put = env["indexer"].put_counts

    def put_roi_xoa(note_id, counts):
        real_put(note_id, counts)
        n.notes_table().delete_item(Key={"noteId": note_id})
    env["indexer"].put_counts = put_roi_xoa
    try:
        res = ix.index_note(nid, f"notes/{nid}.md")
    finally:
        env["indexer"].put_counts = real_put
    assert "skipped" in res
    assert env["indexer"].tokens_of_note(nid) == set()  # đã dọn sạch


def test_reindex_all_sua_bo_dem_va_don_chi_muc_ma(env):
    import reindex_all as ra
    n, ix = env["notes_api"], env["indexer"]
    _, a = call(n, "POST /notes", body={"userId": "u1", "title": "T", "content": "lambda"})
    ix.handler(s3_event(a["noteId"]), None)
    # tạo lệch: bộ đếm sai + token của ghi chú không tồn tại
    n.notes_table().put_item(Item={"noteId": "__STATS__", "totalNotes": 99})
    env["indexer"].put_counts("note-maxxxxxxxxxx", {"ma": 1, "ma_ma": 1})
    dry = ra.reindex_all(dry_run=True)
    assert dry["ghostNotesCleaned"] == 1 and n.notes_table().get_item(Key={"noteId": "__STATS__"})["Item"]["totalNotes"] == 99
    out = ra.reindex_all()
    assert out["totalNotes"] == 1 and out["ghostNotesCleaned"] == 1
    assert n.notes_table().get_item(Key={"noteId": "__STATS__"})["Item"]["totalNotes"] == 1
    assert env["indexer"].tokens_of_note("note-maxxxxxxxxxx") == set()
