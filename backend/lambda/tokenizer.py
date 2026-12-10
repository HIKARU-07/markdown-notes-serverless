import re

def tachTu(vanBan):
    # Chuyển chữ thường
    vanBan = vanBan.lower()
    # Tách từng từ bỏ dấu câu
    danhSachTu = re.findall(r"\w+", vanBan)
    return danhSachTu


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