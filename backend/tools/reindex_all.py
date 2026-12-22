"""Dựng lại toàn bộ chỉ mục tìm kiếm và bộ đếm totalNotes từ dữ liệu gốc (DynamoDB + S3).

Khi nào chạy: sau khi đổi tokenizer, nghi ngờ chỉ mục lệch, hoặc S3 từng bỏ lỡ sự kiện.
Chạy (CloudShell, thư mục backend):  BUCKET=<tên bucket> python3 tools/reindex_all.py [--dry-run]
Có thể đổi bảng bằng NOTES_TABLE / INDEX_TABLE (ví dụ môi trường -iac).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lambda"))

import indexer  # noqa: E402
from common import index_table, notes_table  # noqa: E402
from index_store import delete_tokens  # noqa: E402


def _scan_all(table, **kwargs):
    while True:
        res = table.scan(**kwargs)
        yield from res["Items"]
        if "LastEvaluatedKey" not in res:
            return
        kwargs["ExclusiveStartKey"] = res["LastEvaluatedKey"]


def reindex_all(dry_run=False):
    notes = [i for i in _scan_all(notes_table()) if not i["noteId"].startswith("__")]
    valid = {i["noteId"] for i in notes}

    # 1) Dọn "chỉ mục ma": token của ghi chú không còn trong MarkdownNotes
    ghosts = {}
    for it in _scan_all(index_table(), ProjectionExpression="#t, noteId",
                        ExpressionAttributeNames={"#t": "token"}):
        if it["noteId"] not in valid:
            ghosts.setdefault(it["noteId"], set()).add(it["token"])
    if not dry_run:
        for nid, toks in ghosts.items():
            delete_tokens(nid, toks)

    # 2) Lập lại chỉ mục từng ghi chú
    done = 0
    for item in notes:
        if not dry_run:
            indexer.index_note(item["noteId"], item["s3Key"])
        done += 1

    # 3) Đặt lại bộ đếm N cho đúng số ghi chú thật
    if not dry_run:
        notes_table().update_item(
            Key={"noteId": "__STATS__"}, UpdateExpression="SET totalNotes = :n",
            ExpressionAttributeValues={":n": len(notes)})
    return {"notes": done, "ghostNotesCleaned": len(ghosts), "totalNotes": len(notes), "dryRun": dry_run}


if __name__ == "__main__":
    print(reindex_all(dry_run="--dry-run" in sys.argv))
