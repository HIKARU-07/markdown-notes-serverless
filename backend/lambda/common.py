"""Hàm dùng chung cho cả 3 Lambda (notes-api, search-api, indexer)."""
import json
import os
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from botocore.config import Config

REGION = "us-east-1"
BUCKET = os.environ.get("BUCKET", "")
NOTES_TABLE = os.environ.get("NOTES_TABLE", "MarkdownNotes")
INDEX_TABLE = os.environ.get("INDEX_TABLE", "MarkdownInvertedIndex")

# Client được tạo lười (lần gọi đầu) và giữ lại để tái sử dụng giữa các lần gọi Lambda.
_cache = {}


def s3():
    if "s3" not in _cache:
        # SigV4 để presigned URL hoạt động đúng với bucket ở us-east-1
        _cache["s3"] = boto3.client(
            "s3", region_name=REGION, config=Config(signature_version="s3v4")
        )
    return _cache["s3"]


def ddb():
    if "ddb" not in _cache:
        _cache["ddb"] = boto3.resource("dynamodb", region_name=REGION)
    return _cache["ddb"]


def notes_table():
    return ddb().Table(NOTES_TABLE)


def index_table():
    return ddb().Table(INDEX_TABLE)


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _json_default(o):
    # DynamoDB trả số dạng Decimal, json.dumps không hiểu nên đổi sang int/float
    if isinstance(o, Decimal):
        return int(o) if o == o.to_integral_value() else float(o)
    raise TypeError(f"Không chuyển được {type(o)} sang JSON")


def response(status, body=None):
    res = {
        "statusCode": status,
        "headers": {"Content-Type": "application/json; charset=utf-8"},
    }
    if body is not None:
        res["body"] = json.dumps(body, default=_json_default, ensure_ascii=False)
    return res


def error(status, message):
    return response(status, {"message": message})


def parse_body(event):
    """Trả về dict, hoặc None nếu body không phải JSON object hợp lệ."""
    try:
        data = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None
