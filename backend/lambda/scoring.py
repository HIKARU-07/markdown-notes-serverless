"""Tính điểm TF-IDF. Không gọi AWS nên test được ngay trên máy."""
import math


def idf(n_docs, df):
    # Công thức thiết kế gốc là log(N/df). Khi df = N (từ có ở mọi ghi chú)
    # hoặc N = 1 thì log(1) = 0 và mọi kết quả đều 0 điểm.
    # Dùng log(1 + N/df) để điểm luôn > 0 nhưng từ hiếm vẫn nặng hơn từ phổ biến.
    n_docs = max(n_docs, df)  # phòng trường hợp bộ đếm totalNotes bị lệch
    return math.log(1 + n_docs / df)


def rank(hits, n_docs):
    """hits: {token: {noteId: tf}}.  Trả về [(noteId, score)] giảm dần."""
    scores = {}
    for postings in hits.values():
        df = len(postings)
        if df == 0:
            continue
        weight = idf(n_docs, df)
        for note_id, tf in postings.items():
            scores[note_id] = scores.get(note_id, 0.0) + float(tf) * weight
    return sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
