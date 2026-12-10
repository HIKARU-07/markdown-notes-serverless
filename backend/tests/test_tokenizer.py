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