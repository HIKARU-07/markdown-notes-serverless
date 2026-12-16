"""Lambda notes-api: CRUD ghi chú + presigned URL cho tệp đính kèm.
API Gateway HTTP API (payload 2.0) gửi event có 'routeKey', ví dụ 'GET /notes/{noteId}'.
"""
import re
import uuid
from urllib.parse import unquote

from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

import index_store
from common import (BUCKET, error, now_iso, notes_table, parse_body, response, s3)

MAX_TITLE = 200
MAX_CONTENT = 200_000
SAFE_FILE_NAME = re.compile(r"^[\w.\- ]{1,100}$")
UPLOAD_EXPIRES = 300


def note_key(note_id):
    return f"notes/{note_id}.md"


def get_item(note_id):
    if note_id.startswith("__"):  # item thống kê nội bộ, không phải ghi chú
        return None
    return notes_table().get_item(Key={"noteId": note_id}).get("Item")


def read_content(item):
    obj = s3().get_object(Bucket=BUCKET, Key=item["s3Key"])
    return obj["Body"].read().decode("utf-8")


def write_content(key, content):
    s3().put_object(
        Bucket=BUCKET, Key=key, Body=content.encode("utf-8"),
        ContentType="text/markdown; charset=utf-8",
    )


def add_total(delta):
    notes_table().update_item(
        Key={"noteId": "__STATS__"},
        UpdateExpression="ADD totalNotes :d",
        ExpressionAttributeValues={":d": delta},
    )


def create_note(event):
    data = parse_body(event)
    if data is None:
        return error(400, "Body phải là JSON hợp lệ")
    user_id = str(data.get("userId", "")).strip()
    title = str(data.get("title", "")).strip()
    content = data.get("content", "")
    tags = data.get("tags", [])
    if not user_id or not title or not isinstance(content, str):
        return error(400, "Cần có userId, title và content")
    if len(title) > MAX_TITLE or len(content) > MAX_CONTENT:
        return error(400, "Tiêu đề hoặc nội dung quá dài")
    if not isinstance(tags, list):
        return error(400, "tags phải là danh sách")

    note_id = "note-" + uuid.uuid4().hex[:12]
    key = note_key(note_id)
    # Ghi DynamoDB TRƯỚC, S3 SAU: ghi S3 sẽ kích hoạt indexer, mà indexer cần
    # đọc tiêu đề trong DynamoDB nên bản ghi phải có sẵn.
    notes_table().put_item(Item={
        "noteId": note_id, "userId": user_id, "title": title, "s3Key": key,
        "tags": [str(t) for t in tags][:10], "updatedAt": now_iso(),
    })
    add_total(1)
    write_content(key, content)
    return response(201, {"message": "Note created successfully", "noteId": note_id})


def list_notes(event):
    user_id = ((event.get("queryStringParameters") or {}).get("userId") or "").strip()
    if not user_id:
        return error(400, "Cần có tham số userId")
    kwargs = {"IndexName": "UserIndex", "KeyConditionExpression": Key("userId").eq(user_id)}
    items = []
    while True:
        res = notes_table().query(**kwargs)
        items += res["Items"]
        if "LastEvaluatedKey" not in res:
            break
        kwargs["ExclusiveStartKey"] = res["LastEvaluatedKey"]
    notes = [{"noteId": i["noteId"], "title": i.get("title", ""),
              "updatedAt": i.get("updatedAt", "")} for i in items]
    notes.sort(key=lambda n: n["updatedAt"], reverse=True)
    return response(200, {"notes": notes})


def get_note(event):
    item = get_item(event["pathParameters"]["noteId"])
    if item is None:
        return error(404, "Không tìm thấy ghi chú")
    return response(200, {
        "noteId": item["noteId"], "userId": item["userId"], "title": item["title"],
        "tags": item.get("tags", []), "updatedAt": item.get("updatedAt", ""),
        "content": read_content(item),
    })


def update_note(event):
    note_id = event["pathParameters"]["noteId"]
    item = get_item(note_id)
    if item is None:
        return error(404, "Không tìm thấy ghi chú")
    data = parse_body(event)
    if data is None:
        return error(400, "Body phải là JSON hợp lệ")

    title = str(data.get("title", item["title"])).strip()
    content = data.get("content")
    if content is None:
        content = read_content(item)
    if not title or not isinstance(content, str):
        return error(400, "title/content không hợp lệ")
    if len(title) > MAX_TITLE or len(content) > MAX_CONTENT:
        return error(400, "Tiêu đề hoặc nội dung quá dài")

    notes_table().update_item(
        Key={"noteId": note_id},
        UpdateExpression="SET #t = :t, updatedAt = :u",
        ExpressionAttributeNames={"#t": "title"},
        ExpressionAttributeValues={":t": title, ":u": now_iso()},
    )
    # Luôn ghi lại file .md (kể cả khi chỉ đổi tiêu đề) để S3 kích hoạt indexer
    write_content(item["s3Key"], content)
    return response(200, {"message": "Note updated successfully", "noteId": note_id})


def delete_note(event):
    note_id = event["pathParameters"]["noteId"]
    item = get_item(note_id)
    if item is None:
        return error(404, "Không tìm thấy ghi chú")

    # Xóa bản ghi trước để indexer (nếu còn sự kiện treo) không dựng lại chỉ mục
    notes_table().delete_item(Key={"noteId": note_id})
    add_total(-1)
    index_store.delete_tokens(note_id, index_store.tokens_of_note(note_id))

    s3().delete_object(Bucket=BUCKET, Key=item["s3Key"])
    prefix = f"attachments/{note_id}/"
    listed = s3().list_objects_v2(Bucket=BUCKET, Prefix=prefix)
    objs = [{"Key": o["Key"]} for o in listed.get("Contents", [])]
    if objs:
        s3().delete_objects(Bucket=BUCKET, Delete={"Objects": objs})
    return response(204)


def request_upload_url(event):
    note_id = event["pathParameters"]["noteId"]
    if get_item(note_id) is None:
        return error(404, "Không tìm thấy ghi chú")
    data = parse_body(event)
    if data is None:
        return error(400, "Body phải là JSON hợp lệ")
    name = str(data.get("fileName", ""))
    ctype = str(data.get("contentType", "application/octet-stream"))
    if not SAFE_FILE_NAME.match(name) or name.startswith("."):
        return error(400, "fileName không hợp lệ (chỉ chữ, số, dấu chấm, gạch)")
    key = f"attachments/{note_id}/{name}"
    url = s3().generate_presigned_url(
        "put_object",
        Params={"Bucket": BUCKET, "Key": key, "ContentType": ctype},
        ExpiresIn=UPLOAD_EXPIRES,
    )
    return response(200, {"uploadUrl": url, "s3Key": key, "expiresIn": UPLOAD_EXPIRES})


def request_download_url(event):
    note_id = event["pathParameters"]["noteId"]
    name = unquote(event["pathParameters"]["fileName"])
    if not SAFE_FILE_NAME.match(name):
        return error(400, "fileName không hợp lệ")
    key = f"attachments/{note_id}/{name}"
    try:
        s3().head_object(Bucket=BUCKET, Key=key)
    except ClientError:
        return error(404, "Không tìm thấy tệp đính kèm")
    url = s3().generate_presigned_url(
        "get_object", Params={"Bucket": BUCKET, "Key": key}, ExpiresIn=UPLOAD_EXPIRES
    )
    return response(200, {"downloadUrl": url, "expiresIn": UPLOAD_EXPIRES})


ROUTES = {
    "POST /notes": create_note,
    "GET /notes": list_notes,
    "GET /notes/{noteId}": get_note,
    "PUT /notes/{noteId}": update_note,
    "DELETE /notes/{noteId}": delete_note,
    "POST /notes/{noteId}/attachments": request_upload_url,
    "GET /notes/{noteId}/attachments/{fileName}": request_download_url,
}


def handler(event, context):
    route = event.get("routeKey")
    fn = ROUTES.get(route)
    if fn is None:
        return error(404, f"Route không tồn tại: {route}")
    try:
        return fn(event)
    except Exception as e:  # lỗi bất ngờ: ghi log để xem trong CloudWatch, trả 500
        print(f"ERROR {route}: {type(e).__name__}: {e}")
        return error(500, "Lỗi máy chủ")
