"""Lambda search-api: GET /search?q=...&userId=..."""
from common import api_handler, ddb, error, notes_table, NOTES_TABLE, response
from index_store import postings
from scoring import rank
from tokenizer import tokenize

MAX_RESULTS = 20
MAX_QUERY_CHARS = 200   # chặn truy vấn dài bất thường (mỗi token = ít nhất 1 lần Query DynamoDB)
MAX_QUERY_TOKENS = 30
BATCH = 100             # BatchGetItem tối đa 100 key mỗi lần


def _load_notes(note_ids):
    """Lấy thông tin các ghi chú; xử lý cả UnprocessedKeys (DynamoDB có thể trả thiếu)."""
    found = {}
    keys = [{"noteId": n} for n in note_ids]
    for i in range(0, len(keys), BATCH):
        request = {NOTES_TABLE: {"Keys": keys[i:i + BATCH]}}
        for _ in range(5):
            res = ddb().batch_get_item(RequestItems=request)
            for item in res["Responses"].get(NOTES_TABLE, []):
                found[item["noteId"]] = item
            request = res.get("UnprocessedKeys") or {}
            if not request:
                break
    return found


@api_handler("search-api")
def handler(event, context):
    qs = event.get("queryStringParameters") or {}
    q = (qs.get("q") or "").strip()
    user_id = (qs.get("userId") or "").strip()
    if not q or not user_id:
        return error(400, "Cần có tham số q và userId")
    if len(q) > MAX_QUERY_CHARS:
        return error(400, f"Từ khóa tối đa {MAX_QUERY_CHARS} ký tự")

    tokens = set(tokenize(q))  # gồm từ đơn và bigram, giống lúc lập chỉ mục
    if len(tokens) > MAX_QUERY_TOKENS:
        return error(400, "Từ khóa có quá nhiều từ")
    if not tokens:  # ví dụ q = "!!!"
        return response(200, {"keyword": q, "results": []})

    stats = notes_table().get_item(Key={"noteId": "__STATS__"}).get("Item", {})
    n_docs = int(stats.get("totalNotes", 0))

    hits = {tok: postings(tok) for tok in tokens}
    ranked = rank(hits, n_docs)

    # Tải thông tin theo từng đợt 100 ghi chú theo thứ tự điểm và dừng khi đủ 20 kết quả:
    # ghi chú của người khác/đã xóa bị loại ở đây nên không thể tải trước toàn bộ danh sách.
    results = []
    for start in range(0, len(ranked), BATCH):
        chunk = ranked[start:start + BATCH]
        notes = _load_notes([nid for nid, _ in chunk])
        for nid, score in chunk:
            item = notes.get(nid)
            if item is None or item.get("userId") != user_id:
                continue  # ghi chú đã xóa, hoặc của người khác
            results.append({"noteId": nid, "title": item.get("title", ""), "score": round(score, 4)})
            if len(results) == MAX_RESULTS:
                return response(200, {"keyword": q, "results": results})
    return response(200, {"keyword": q, "results": results})
