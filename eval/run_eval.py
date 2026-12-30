#!/usr/bin/env python3
"""So sánh các biến thể tìm kiếm từ khóa trên bộ dữ liệu tiếng Việt, chạy hoàn toàn trên máy (không cần AWS).

  python3 eval/run_eval.py [eval/dataset.json]

Mỗi biến thể = (cách tách từ, công thức điểm). 'production' là đúng cấu hình đang chạy trên AWS
(tokenizer.tokenize + scoring.rank). Các biến thể khác chỉ để nghiên cứu, KHÔNG đổi code chạy thật
trừ khi kết quả đo cho thấy rõ ràng tốt hơn và nhóm đã cập nhật tài liệu.
Chỉ số: Recall@5, MRR (xếp hạng nghịch đảo của kết quả đúng đầu tiên), nDCG@5.
"""
import json
import math
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend", "lambda"))
import scoring  # noqa: E402
import tokenizer  # noqa: E402

STOPWORDS = set("là và của cho các một những được có trong khi để với theo từ này đó nó rồi thì mà không".split())


def fold(text):
    """Bỏ dấu tiếng Việt: 'cơ sở dữ liệu' -> 'co so du lieu' (đ -> d)."""
    t = unicodedata.normalize("NFD", text.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def tok_prod(text):
    return tokenizer.tokenize(text)


def tok_unigram(text):
    return tokenizer.tokenize(text, dungBigram=False)


def tok_fold(text):  # từ gốc + từ đã bỏ dấu (khi khác nhau)
    base = tokenizer.tokenize(text)
    return base + [fold(t) for t in base if fold(t) != t]


def tok_stop(text):
    words = [w for w in tokenizer.tachTu(text) if w not in STOPWORDS]
    return words + tokenizer.taoBigram(words)


def tok_fold_stop(text):
    base = tok_stop(text)
    return base + [fold(t) for t in base if fold(t) != t]


def score_tfidf(hits, n_docs, doc_len):
    return scoring.rank(hits, n_docs)


def score_logtf(hits, n_docs, doc_len):
    out = {}
    for post in hits.values():
        df = len(post)
        if not df:
            continue
        w = scoring.idf(n_docs, df)
        for nid, tf in post.items():
            out[nid] = out.get(nid, 0.0) + (1 + math.log(tf)) * w
    return sorted(out.items(), key=lambda kv: kv[1], reverse=True)


def score_bm25(hits, n_docs, doc_len, k1=1.2, b=0.75):
    avg = sum(doc_len.values()) / max(1, len(doc_len))
    out = {}
    for post in hits.values():
        df = len(post)
        if not df:
            continue
        idf = math.log(1 + (n_docs - df + 0.5) / (df + 0.5))
        for nid, tf in post.items():
            out[nid] = out.get(nid, 0.0) + idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * doc_len[nid] / avg))
    return sorted(out.items(), key=lambda kv: kv[1], reverse=True)


VARIANTS = {
    "production (đơn+bigram, TF-IDF)": (tok_prod, score_tfidf),
    "chỉ từ đơn": (tok_unigram, score_tfidf),
    "+ bỏ dấu": (tok_fold, score_tfidf),
    "+ bỏ stopword": (tok_stop, score_tfidf),
    "+ bỏ dấu + bỏ stopword": (tok_fold_stop, score_tfidf),
    "production, log-TF": (tok_prod, score_logtf),
    "production, BM25": (tok_prod, score_bm25),
}


def build(notes, tok):
    index, doc_len = {}, {}
    for nid, n in notes.items():
        counts = {}
        for t in tok(n["title"] + "\n" + n["content"]):
            counts[t] = counts.get(t, 0) + 1
        doc_len[nid] = sum(counts.values())
        for t, c in counts.items():
            index.setdefault(t, {})[nid] = c
    return index, doc_len


def evaluate(data, tok, scorer, k=5):
    index, doc_len = build(data["notes"], tok)
    n = len(data["notes"])
    rec, mrr, ndcg = [], [], []
    for item in data["queries"]:
        hits = {t: index.get(t, {}) for t in sorted(set(tok(item["q"])))}
        ranked = [nid for nid, _ in scorer(hits, n, doc_len)]
        rel = set(item["relevant"])
        top = ranked[:k]
        rec.append(len(rel & set(top)) / len(rel))
        first = next((i + 1 for i, nid in enumerate(ranked) if nid in rel), None)
        mrr.append(1 / first if first else 0.0)
        dcg = sum(1 / math.log2(i + 2) for i, nid in enumerate(top) if nid in rel)
        idcg = sum(1 / math.log2(i + 2) for i in range(min(len(rel), k)))
        ndcg.append(dcg / idcg)
    m = lambda xs: sum(xs) / len(xs)
    return m(rec), m(mrr), m(ndcg)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset.json")
    data = json.load(open(path, encoding="utf-8"))
    print(f"{len(data['notes'])} ghi chú, {len(data['queries'])} truy vấn\n")
    print(f"{'Biến thể':38s} {'Recall@5':>9s} {'MRR':>7s} {'nDCG@5':>8s}")
    for name, (tok, scorer) in VARIANTS.items():
        r, m, n = evaluate(data, tok, scorer)
        print(f"{name:38s} {r:9.3f} {m:7.3f} {n:8.3f}")
