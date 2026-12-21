"""Tách từ cho chỉ mục và truy vấn (dùng chung để hai bên luôn khớp nhau)."""
import re
import unicodedata

# DynamoDB giới hạn khóa phân vùng 2048 byte; từ dài bất thường (chuỗi base64, hash...)
# không có giá trị tìm kiếm nên bỏ qua để không làm hỏng cả lần lập chỉ mục.
MAX_TOKEN_LEN = 64

_URL = re.compile(r"https?://\S+|www\.\S+")
_MD_LINK_TARGET = re.compile(r"\]\([^)]*\)")  # phần (đường dẫn) của [chữ](đường dẫn) và ![alt](đường dẫn)
_HTML_TAG = re.compile(r"<[^>]+>")


def lamSach(vanBan):
    # Chuẩn hóa Unicode về NFC: cùng một chữ "ế" có thể gõ dạng 1 ký tự (NFC) hoặc
    # 2 ký tự "e" + dấu (NFD); \w không coi dấu rời là chữ nên bản NFD bị tách sai.
    vanBan = unicodedata.normalize("NFC", vanBan)
    vanBan = _MD_LINK_TARGET.sub("]", vanBan)  # bỏ đường dẫn của link/ảnh Markdown
    vanBan = _URL.sub(" ", vanBan)             # bỏ URL trần
    vanBan = _HTML_TAG.sub(" ", vanBan)        # bỏ thẻ HTML
    return vanBan


def tachTu(vanBan):
    # Chuyển chữ thường
    vanBan = lamSach(vanBan).lower()
    # Tách từng từ bỏ dấu câu, bỏ từ quá dài
    danhSachTu = re.findall(r"\w+", vanBan)
    return [tu for tu in danhSachTu if len(tu) <= MAX_TOKEN_LEN]


def taoBigram(danhSachTu):
    # Ghép hai từ đứng cạnh nhau
    ketQua = []
    for i in range(len(danhSachTu) - 1):
        capTu = danhSachTu[i] + "_" + danhSachTu[i + 1]
        ketQua.append(capTu)
    return ketQua


def tokenize(vanBan, dungBigram=True):
    # Gộp từ đơn (và bigram) thành một danh sách
    cacTu = tachTu(vanBan)
    ketQua = list(cacTu)
    if dungBigram:
        ketQua = ketQua + taoBigram(cacTu)
    return ketQua


def termCounts(vanBan):
    # Đếm mỗi từ xuất hiện bao nhiêu lần
    dem = {}
    for tu in tokenize(vanBan):
        if tu in dem:
            dem[tu] = dem[tu] + 1
        else:
            dem[tu] = 1
    return dem
