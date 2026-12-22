import sys
import os

# Giúp file test tìm thấy thư mục lambda
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lambda"))

from tokenizer import tokenize, termCounts


def testChuThuongVaDauCau():
    ketQua = tokenize("Hello, World!", dungBigram=False)
    assert ketQua == ["hello", "world"]


def testBigramTiengViet():
    ketQua = tokenize("Điện toán đám mây")
    assert "điện" in ketQua
    assert "điện_toán" in ketQua
    assert "đám_mây" in ketQua


def testDemTu():
    ketQua = termCounts("mây mây mây")
    assert ketQua["mây"] == 3


def testNfdVaNfcCungKetQua():
    import unicodedata
    goc = "Điện toán đám mây, tiếng Việt"
    nfc = unicodedata.normalize("NFC", goc)
    nfd = unicodedata.normalize("NFD", goc)
    assert nfc != nfd
    assert tokenize(nfd) == tokenize(nfc)
    assert "tiếng" in tokenize(nfd, dungBigram=False)


def testBoTuQuaDaiVaUrl():
    ketQua = tokenize("ok " + "a" * 65 + " xong", dungBigram=False)
    assert ketQua == ["ok", "xong"]  # token 65 ký tự bị bỏ
    ketQua = tokenize("Xem https://docs.aws.amazon.com/lambda và [tài liệu](https://x.vn/a.html) ![ảnh](img/a.png)",
                      dungBigram=False)
    assert "https" not in ketQua and "docs" not in ketQua and "html" not in ketQua and "png" not in ketQua
    assert "tài" in ketQua and "liệu" in ketQua and "ảnh" in ketQua  # chữ hiển thị vẫn được giữ


def testBigramKhongNoiQuaTuBiBo():
    assert tokenize("a bb", dungBigram=True) == ["a", "bb", "a_bb"]

