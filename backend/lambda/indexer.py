"""Lambda indexer: S3 báo có file notes/<id>.md mới -> cập nhật Inverted Index."""
from urllib.parse import unquote_plus

from botocore.exceptions import ClientError

from common import BUCKET, log, notes_table, s3
from index_store import delete_tokens, put_counts, tokens_of_note
from tokenizer import termCounts


def _exists(note_id):
    return notes_table().get_item(Key={"noteId": note_id}).get("Item")


def index_note(note_id, key):
    # Ghi chú đã bị xóa -> không dựng lại chỉ mục (tránh "chỉ mục ma")
    item = _exists(note_id)
    if item is None:
        return {"noteId": note_id, "skipped": "note không còn trong MarkdownNotes"}

    try:
        obj = s3().get_object(Bucket=BUCKET, Key=key)
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            return {"noteId": note_id, "skipped": "file S3 không còn"}
        raise
    content = obj["Body"].read().decode("utf-8")

    # Lập chỉ mục cả tiêu đề lẫn nội dung
    counts = termCounts(item.get("title", "") + "\n" + content)

    stale = tokens_of_note(note_id) - set(counts)  # token cũ không còn trong bản mới
    put_counts(note_id, counts)   # ghi token mới trước, xóa token cũ sau
    delete_tokens(note_id, stale)

    # Nếu ghi chú bị xóa đúng lúc đang lập chỉ mục thì dọn lại phần vừa ghi
    if _exists(note_id) is None:
        delete_tokens(note_id, tokens_of_note(note_id))
        return {"noteId": note_id, "skipped": "note bị xóa trong lúc lập chỉ mục"}
    return {"noteId": note_id, "tokens": len(counts), "removed": len(stale)}


def handler(event, context):
    # Không bắt lỗi ở đây: để Lambda báo lỗi thì chỉ số Errors tăng (cảnh báo) và
    # S3 tự gọi lại (sự kiện bất đồng bộ được thử lại 2 lần).
    results = []
    for rec in event.get("Records", []):
        key = unquote_plus(rec["s3"]["object"]["key"])  # key trong sự kiện bị URL-encode
        if not (key.startswith("notes/") and key.endswith(".md")):
            continue
        note_id = key[len("notes/"):-len(".md")]
        result = index_note(note_id, key)
        log(level="INFO", fn="indexer", **result)  # hiện trong CloudWatch Logs
        results.append(result)
    return {"indexed": results}
