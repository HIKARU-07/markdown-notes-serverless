"""Thao tác với bảng MarkdownInvertedIndex."""
from boto3.dynamodb.conditions import Key

from common import index_table


def _query_all(**kwargs):
    items = []
    while True:
        res = index_table().query(**kwargs)
        items += res["Items"]
        if "LastEvaluatedKey" not in res:
            return items
        kwargs["ExclusiveStartKey"] = res["LastEvaluatedKey"]


def tokens_of_note(note_id):
    """Các token hiện có của một ghi chú (tra bằng GSI NoteIdIndex)."""
    items = _query_all(
        IndexName="NoteIdIndex", KeyConditionExpression=Key("noteId").eq(note_id)
    )
    return {i["token"] for i in items}


def delete_tokens(note_id, tokens):
    with index_table().batch_writer() as bw:
        for tok in tokens:
            bw.delete_item(Key={"token": tok, "noteId": note_id})


def put_counts(note_id, counts):
    with index_table().batch_writer() as bw:
        for tok, tf in counts.items():
            bw.put_item(Item={"token": tok, "noteId": note_id, "tf": tf})


def postings(token):
    """{noteId: tf} của một token."""
    items = _query_all(KeyConditionExpression=Key("token").eq(token))
    return {i["noteId"]: i["tf"] for i in items}
