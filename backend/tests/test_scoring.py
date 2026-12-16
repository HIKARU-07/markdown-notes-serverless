import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lambda"))

from scoring import idf, rank


def testTuHiemDiemCaoHonTuPhoBien():
    # "aws" có ở 3 ghi chú, "lambda" chỉ có ở 1 -> "lambda" nặng hơn
    assert idf(3, 1) > idf(3, 3)


def testDiemKhongBangKhongKhiMoiGhiChuDeuCoTu():
    assert idf(1, 1) > 0
    assert idf(5, 5) > 0


def testTfCaoXepTruoc():
    ketQua = rank({"x": {"a": 5, "b": 1, "c": 1}}, 3)
    assert ketQua[0][0] == "a"


def testCongDiemNhieuTu():
    hits = {"aws": {"a": 1, "b": 1}, "lambda": {"a": 1}}
    ketQua = dict(rank(hits, 2))
    assert ketQua["a"] > ketQua["b"]


def testKhongCoKetQua():
    assert rank({}, 5) == []
    assert rank({"x": {}}, 5) == []
