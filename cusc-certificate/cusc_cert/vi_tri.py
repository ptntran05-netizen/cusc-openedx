"""Kiem tra JSON vi tri cac o tren phoi (don vi: % cua phoi A4 ngang)."""

O_CHU = ("ho_va_ten", "ten_khoa_hoc", "don_vi", "thoi_luong", "ngay_cap", "ngay_cap_en", "ma_so", "chuc_vu", "nguoi_ky")
TRUONG = {k: ("x", "y", "co_chu", "canh") for k in O_CHU}
# Kieu chu (khong bat buoc) cho o chu: mau "#rrggbb", font cond/sans/serif, dam, in_hoa
FONT = ("cond", "sans", "serif")
TRUONG.update({"chu_ky": ("x", "y", "rong", "cao"), "logo": ("x", "y", "rong", "cao"), "qr": ("x", "y", "rong")})
GIOI_HAN = {"x": (-20.0, 120.0), "y": (-20.0, 120.0), "co_chu": (0.2, 20.0), "rong": (0.5, 100.0), "cao": (0.5, 100.0)}


class ViTriKhongHopLe(ValueError):
    pass


def lam_sach(vi_tri, day_du=True):
    """
    Tra ve dict vi tri hop le. O = None nghia la tat o do. Sai thi bao ViTriKhongHopLe.
    day_du=False (chuyen du lieu cu): bo qua o la va truong thieu/sai thay vi bao loi.
    """
    if not isinstance(vi_tri, dict):
        raise ViTriKhongHopLe("vi_tri phai la mot doi tuong JSON")
    kq = {}
    for o, gia_tri in vi_tri.items():
        if o not in TRUONG:
            if not day_du:
                continue
            raise ViTriKhongHopLe("O khong ton tai: %s" % o)
        if gia_tri is None:
            kq[o] = None
            continue
        if not isinstance(gia_tri, dict):
            if not day_du:
                continue
            raise ViTriKhongHopLe("O %s phai la doi tuong hoac null" % o)
        sach = {}
        for truong in TRUONG[o]:
            try:
                if truong not in gia_tri:
                    raise ViTriKhongHopLe("O %s thieu %s" % (o, truong))
                v = gia_tri[truong]
                if truong == "canh":
                    if v not in ("giua", "trai"):
                        raise ViTriKhongHopLe("O %s: canh phai la giua hoac trai" % o)
                    sach[truong] = v
                    continue
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    raise ViTriKhongHopLe("O %s: %s phai la so" % (o, truong))
                thap, cao = GIOI_HAN[truong]
                if not thap <= float(v) <= cao:
                    raise ViTriKhongHopLe("O %s: %s ngoai khoang %s..%s" % (o, truong, thap, cao))
                sach[truong] = round(float(v), 2)
            except ViTriKhongHopLe:
                if day_du:
                    raise
        if o in O_CHU:
            for truong, v in gia_tri.items():
                if truong in TRUONG[o]:
                    continue
                try:
                    sach[truong] = _kieu(o, truong, v)
                except ViTriKhongHopLe:
                    if day_du:
                        raise
        elif day_du:
            la = [t for t in gia_tri if t not in TRUONG[o]]
            if la:
                raise ViTriKhongHopLe("O %s khong co truong %s" % (o, la[0]))
        if sach:
            kq[o] = sach
    return kq


def _kieu(o, truong, v):
    """Kiem tra mot truong kieu chu tuy chon cua o chu."""
    if truong == "mau":
        if isinstance(v, str) and len(v) == 7 and v[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in v[1:]):
            return v.lower()
        raise ViTriKhongHopLe("O %s: mau phai dang #rrggbb" % o)
    if truong == "font":
        if v in FONT:
            return v
        raise ViTriKhongHopLe("O %s: font phai la %s" % (o, "/".join(FONT)))
    if truong in ("dam", "in_hoa"):
        if isinstance(v, bool):
            return v
        raise ViTriKhongHopLe("O %s: %s phai la true/false" % (o, truong))
    raise ViTriKhongHopLe("O %s khong co truong %s" % (o, truong))
