"""Lambda notes-api: CRUD ghi chú + presigned URL cho tệp đính kèm.
API Gateway HTTP API (payload 2.0) gửi event có 'routeKey', ví dụ 'GET /notes/{noteId}'.

Tuần 3: mọi route theo noteId đều bắt buộc ?userId=... và phải khớp chủ ghi chú (403 nếu sai);
tạo/xóa ghi chú dùng giao dịch DynamoDB để bộ đếm totalNotes không bị lệch.
"""
import re
import uuid
from urllib.parse import unquote

from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

import index_store
from common import (BUCKET, NOTES_TABLE, api_handler, ddb, error, now_iso,
                    notes_table, parse_body, response, s3)

MAX_TITLE = 200
MAX_CONTENT = 200_000
MAX_TAGS = 10
MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024  # 10 MB mỗi tệp đính kèm
SAFE_FILE_NAME = re.compile(r"^[\w.\- ]{1,100}$")
UPLOAD_EXPIRES = 300


def note_key(note_id):
    return f"notes/{note_id}.md"


def get_item(note_id):
    if note_id.startswith("__"):  # item thống kê nội bộ, không phải ghi chú
        return None
    return notes_table().get_item(Key={"noteId": note_id}).get("Item")


def check_owner(event, item):
    """None nếu đúng chủ; ngược lại trả về response lỗi (400 thiếu userId, 403 sai chủ)."""
    uid = ((event.get("queryStringParameters") or {}).get("userId") or "").strip()
    if not uid:
        return error(400, "Cần có tham số userId")
    if item["userId"] != uid:
        return error(403, "Bạn không có quyền với ghi chú này")
    return None


def read_content(item):
    obj = s3().get_object(Bucket=BUCKET, Key=item["s3Key"])
    return obj["Body"].read().decode("utf-8")


def write_content(key, content):
    s3().put_object(
        Bucket=BUCKET, Key=key, Body=content.encode("utf-8"),
        ContentType="text/markdown; charset=utf-8",
    )


def _stats_update(delta):
    return {"Update": {
        "TableName": NOTES_TABLE, "Key": {"noteId": "__STATS__"},
        "UpdateExpression": "ADD totalNotes :d",
        "ExpressionAttributeValues": {":d": delta},
    }}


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
    item = {"noteId": note_id, "userId": user_id, "title": title, "s3Key": key,
            "tags": [str(t) for t in tags][:MAX_TAGS], "updatedAt": now_iso()}
    client = ddb().meta.client
    # Ghi DynamoDB TRƯỚC, S3 SAU: ghi S3 sẽ kích hoạt indexer, mà indexer cần
    # đọc tiêu đề trong DynamoDB nên bản ghi phải có sẵn.
    # Bản ghi và bộ đếm nằm trong MỘT giao dịch: hoặc cả hai thành công, hoặc không gì cả.
    client.transact_write_items(TransactItems=[
        {"Put": {"TableName": NOTES_TABLE, "Item": item,
                 "ConditionExpression": "attribute_not_exists(noteId)"}},
        _stats_update(1),
    ])
    try:
        write_content(key, content)
    except Exception:
        # S3 lỗi: hoàn tác để không để lại ghi chú không có nội dung
        client.transact_write_items(TransactItems=[
            {"Delete": {"TableName": NOTES_TABLE, "Key": {"noteId": note_id}}},
            _stats_update(-1),
        ])
        raise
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
    denied = check_owner(event, item)
    if denied:
        return denied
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
    denied = check_owner(event, item)
    if denied:
        return denied
    data = parse_body(event)
    if data is None:
        return error(400, "Body phải là JSON hợp lệ")

    title = data.get("title", item["title"])
    content = data.get("content")
    tags = data.get("tags", item.get("tags", []))
    if not isinstance(title, str) or not title.strip():
        return error(400, "title không hợp lệ")
    title = title.strip()
    if content is None:
        content = read_content(item)
    if not isinstance(content, str) or not isinstance(tags, list):
        return error(400, "content/tags không hợp lệ")
    if len(title) > MAX_TITLE or len(content) > MAX_CONTENT:
        return error(400, "Tiêu đề hoặc nội dung quá dài")

    notes_table().update_item(
        Key={"noteId": note_id},
        UpdateExpression="SET #t = :t, updatedAt = :u, tags = :g",
        ExpressionAttributeNames={"#t": "title"},
        ExpressionAttributeValues={":t": title, ":u": now_iso(),
                                   ":g": [str(t) for t in tags][:MAX_TAGS]},
        ConditionExpression="attribute_exists(noteId)",
    )
    # Luôn ghi lại file .md (kể cả khi chỉ đổi tiêu đề) để S3 kích hoạt indexer
    write_content(item["s3Key"], content)
    return response(200, {"message": "Note updated successfully", "noteId": note_id})


def delete_note(event):
    note_id = event["pathParameters"]["noteId"]
    item = get_item(note_id)
    if item is None:
        return error(404, "Không tìm thấy ghi chú")
    denied = check_owner(event, item)
    if denied:
        return denied

    # Xóa bản ghi trước để indexer (nếu còn sự kiện treo) không dựng lại chỉ mục.
    # Giao dịch có điều kiện: nếu hai yêu cầu xóa chạy đồng thời thì chỉ một bên trừ bộ đếm.
    try:
        ddb().meta.client.transact_write_items(TransactItems=[
            {"Delete": {"TableName": NOTES_TABLE, "Key": {"noteId": note_id},
                        "ConditionExpression": "attribute_exists(noteId)"}},
            _stats_update(-1),
        ])
    except ClientError as e:
        if e.response["Error"]["Code"] == "TransactionCanceledException":
            return error(404, "Không tìm thấy ghi chú")
        raise
    index_store.delete_tokens(note_id, index_store.tokens_of_note(note_id))

    s3().delete_object(Bucket=BUCKET, Key=item["s3Key"])
    prefix = f"attachments/{note_id}/"
    listed = s3().list_objects_v2(Bucket=BUCKET, Prefix=prefix)
    objs = [{"Key": o["Key"]} for o in listed.get("Contents", [])]
    if objs:
        s3().delete_objects(Bucket=BUCKET, Delete={"Objects": objs})
    return response(204)


def _owned_note(event):
    """(item, None) nếu hợp lệ; (None, response_lỗi) nếu không tồn tại hoặc sai chủ."""
    item = get_item(event["pathParameters"]["noteId"])
    if item is None:
        return None, error(404, "Không tìm thấy ghi chú")
    denied = check_owner(event, item)
    return (None, denied) if denied else (item, None)


def request_upload_url(event):
    item, err = _owned_note(event)
    if err:
        return err
    data = parse_body(event)
    if data is None:
        return error(400, "Body phải là JSON hợp lệ")
    name = str(data.get("fileName", ""))
    ctype = str(data.get("contentType", "application/octet-stream"))
    size = data.get("size")
    if not SAFE_FILE_NAME.match(name) or name.startswith("."):
        return error(400, "fileName không hợp lệ (chỉ chữ, số, dấu chấm, gạch)")
    if isinstance(size, bool) or not isinstance(size, int) or not 0 < size <= MAX_ATTACHMENT_BYTES:
        return error(400, f"size (byte) bắt buộc và tối đa {MAX_ATTACHMENT_BYTES}")
    key = f"attachments/{item['noteId']}/{name}"
    # ContentLength được ký vào URL: S3 từ chối nếu tệp gửi lên khác dung lượng đã khai báo
    url = s3().generate_presigned_url(
        "put_object",
        Params={"Bucket": BUCKET, "Key": key, "ContentType": ctype, "ContentLength": size},
        ExpiresIn=UPLOAD_EXPIRES,
    )
    return response(200, {"uploadUrl": url, "s3Key": key, "expiresIn": UPLOAD_EXPIRES})


def list_attachments(event):
    item, err = _owned_note(event)
    if err:
        return err
    prefix = f"attachments/{item['noteId']}/"
    listed = s3().list_objects_v2(Bucket=BUCKET, Prefix=prefix)
    files = [{"fileName": o["Key"][len(prefix):], "size": o["Size"],
              "lastModified": o["LastModified"].strftime("%Y-%m-%dT%H:%M:%SZ")}
             for o in listed.get("Contents", [])]
    return response(200, {"attachments": files})


def request_download_url(event):
    item, err = _owned_note(event)
    if err:
        return err
    name = unquote(event["pathParameters"]["fileName"])
    if not SAFE_FILE_NAME.match(name):
        return error(400, "fileName không hợp lệ")
    key = f"attachments/{item['noteId']}/{name}"
    try:
        s3().head_object(Bucket=BUCKET, Key=key)
    except ClientError:
        return error(404, "Không tìm thấy tệp đính kèm")
    url = s3().generate_presigned_url(
        "get_object",
        # attachment: trình duyệt tải về thay vì mở trực tiếp (tránh chạy HTML/SVG do người dùng tải lên)
        Params={"Bucket": BUCKET, "Key": key,
                "ResponseContentDisposition": f'attachment; filename="{name}"'},
        ExpiresIn=UPLOAD_EXPIRES,
    )
    return response(200, {"downloadUrl": url, "expiresIn": UPLOAD_EXPIRES})


def delete_attachment(event):
    item, err = _owned_note(event)
    if err:
        return err
    name = unquote(event["pathParameters"]["fileName"])
    if not SAFE_FILE_NAME.match(name):
        return error(400, "fileName không hợp lệ")
    key = f"attachments/{item['noteId']}/{name}"
    try:
        s3().head_object(Bucket=BUCKET, Key=key)
    except ClientError:
        return error(404, "Không tìm thấy tệp đính kèm")
    s3().delete_object(Bucket=BUCKET, Key=key)
    return response(204)


ROUTES = {
    "POST /notes": create_note,
    "GET /notes": list_notes,
    "GET /notes/{noteId}": get_note,
    "PUT /notes/{noteId}": update_note,
    "DELETE /notes/{noteId}": delete_note,
    "GET /notes/{noteId}/attachments": list_attachments,
    "POST /notes/{noteId}/attachments": request_upload_url,
    "GET /notes/{noteId}/attachments/{fileName}": request_download_url,
    "DELETE /notes/{noteId}/attachments/{fileName}": delete_attachment,
}


@api_handler("notes-api")
def handler(event, context):
    route = event.get("routeKey")
    fn = ROUTES.get(route)
    if fn is None:
        return error(404, f"Route không tồn tại: {route}")
    return fn(event)
