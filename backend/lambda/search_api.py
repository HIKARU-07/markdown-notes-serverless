"""Lambda search-api: GET /search?q=...&userId=..."""
from boto3.dynamodb.conditions import Key  # noqa: F401  (giữ để dễ mở rộng)

from common import ddb, error, notes_table, NOTES_TABLE, response
from index_store import postings
from scoring import rank
from tokenizer import tokenize

MAX_RESULTS = 20


def _load_notes(note_ids):
    """Lấy thông tin các ghi chú (BatchGetItem tối đa 100 key/lần)."""
    found = {}
    ids = list(note_ids)
    for i in range(0, len(ids), 100):
        chunk = ids[i:i + 100]
        res = ddb().batch_get_item(
            RequestItems={NOTES_TABLE: {"Keys": [{"noteId": n} for n in chunk]}}
        )
        for item in res["Responses"].get(NOTES_TABLE, []):
            found[item["noteId"]] = item
    return found


def handler(event, context):
    qs = event.get("queryStringParameters") or {}
    q = (qs.get("q") or "").strip()
    user_id = (qs.get("userId") or "").strip()
    if not q or not user_id:
        return error(400, "Cần có tham số q và userId")

    tokens = set(tokenize(q))  # gồm từ đơn và bigram, giống lúc lập chỉ mục
    stats = notes_table().get_item(Key={"noteId": "__STATS__"}).get("Item", {})
    n_docs = int(stats.get("totalNotes", 0))

    hits = {tok: postings(tok) for tok in tokens}
    ranked = rank(hits, n_docs)

    notes = _load_notes([nid for nid, _ in ranked])
    results = []
    for nid, score in ranked:
        item = notes.get(nid)
        if item is None or item.get("userId") != user_id:
            continue  # ghi chú đã xóa, hoặc của người khác
        results.append({"noteId": nid, "title": item.get("title", ""), "score": round(score, 4)})
        if len(results) == MAX_RESULTS:
            break
    return response(200, {"keyword": q, "results": results})
