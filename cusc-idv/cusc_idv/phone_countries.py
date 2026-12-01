"""Danh sach quoc gia cho o So dien thoai (ma vung + do dai so thue bao).

Moi dong: (ma ISO, ten tieng Viet, ma quoc gia, [do dai so thue bao], mau dau so di dong, so vi du)
- "do dai so thue bao" = so chu so SAU ma quoc gia, KHONG tinh so 0 dau.
- "mau dau so di dong" (regex) chi khai bao cho nuoc can kiem tra chat (vd Viet Nam).
So luu vao CSDL theo chuan quoc te E.164: +<ma quoc gia><so thue bao>, vd +84912345678.
"""
import re

COUNTRIES = [
    ("VN", "Việt Nam", "84", [9], r"[35789]\d{8}", "912 345 678"),
    ("LA", "Lào", "856", [8, 9, 10], None, "20 2345 6789"),
    ("KH", "Campuchia", "855", [8, 9], None, "91 234 567"),
    ("TH", "Thái Lan", "66", [9], None, "81 234 5678"),
    ("MM", "Myanmar", "95", [7, 8, 9, 10], None, "9 212 3456"),
    ("MY", "Malaysia", "60", [9, 10], None, "12 345 6789"),
    ("SG", "Singapore", "65", [8], None, "8123 4567"),
    ("ID", "Indonesia", "62", [9, 10, 11, 12], None, "812 345 678"),
    ("PH", "Philippines", "63", [10], None, "905 123 4567"),
    ("BN", "Brunei", "673", [7], None, "712 3456"),
    ("TL", "Đông Timor", "670", [8], None, "7721 2345"),
    ("CN", "Trung Quốc", "86", [11], None, "131 2345 6789"),
    ("TW", "Đài Loan", "886", [9], None, "912 345 678"),
    ("HK", "Hồng Kông", "852", [8], None, "5123 4567"),
    ("MO", "Ma Cao", "853", [8], None, "6612 3456"),
    ("JP", "Nhật Bản", "81", [9, 10], None, "90 1234 5678"),
    ("KR", "Hàn Quốc", "82", [9, 10], None, "10 2345 6789"),
    ("MN", "Mông Cổ", "976", [8], None, "8812 3456"),
    ("IN", "Ấn Độ", "91", [10], None, "81234 56789"),
    ("BD", "Bangladesh", "880", [10], None, "1812 345678"),
    ("PK", "Pakistan", "92", [10], None, "301 2345678"),
    ("LK", "Sri Lanka", "94", [9], None, "71 234 5678"),
    ("NP", "Nepal", "977", [10], None, "984 1234567"),
    ("AE", "Các TVQ Ả Rập Thống nhất", "971", [8, 9], None, "50 123 4567"),
    ("SA", "Ả Rập Xê Út", "966", [9], None, "51 234 5678"),
    ("QA", "Qatar", "974", [8], None, "3312 3456"),
    ("KW", "Kuwait", "965", [8], None, "500 12345"),
    ("IL", "Israel", "972", [8, 9], None, "50 234 5678"),
    ("TR", "Thổ Nhĩ Kỳ", "90", [10], None, "501 234 5678"),
    ("US", "Hoa Kỳ", "1", [10], None, "201 555 0123"),
    ("CA", "Canada", "1", [10], None, "506 234 5678"),
    ("MX", "Mexico", "52", [10], None, "222 123 4567"),
    ("BR", "Brazil", "55", [10, 11], None, "11 96123 4567"),
    ("AR", "Argentina", "54", [10, 11], None, "11 2345 6789"),
    ("CL", "Chile", "56", [9], None, "2 2123 4567"),
    ("CO", "Colombia", "57", [10], None, "321 1234567"),
    ("PE", "Peru", "51", [9], None, "912 345 678"),
    ("CU", "Cuba", "53", [8], None, "5 1234567"),
    ("GB", "Vương quốc Anh", "44", [10], None, "7400 123456"),
    ("IE", "Ireland", "353", [9], None, "85 012 3456"),
    ("FR", "Pháp", "33", [9], None, "6 12 34 56 78"),
    ("DE", "Đức", "49", [10, 11], None, "1512 3456789"),
    ("IT", "Ý", "39", [9, 10], None, "312 345 6789"),
    ("ES", "Tây Ban Nha", "34", [9], None, "612 34 56 78"),
    ("PT", "Bồ Đào Nha", "351", [9], None, "912 345 678"),
    ("NL", "Hà Lan", "31", [9], None, "6 12345678"),
    ("BE", "Bỉ", "32", [8, 9], None, "470 12 34 56"),
    ("CH", "Thụy Sĩ", "41", [9], None, "78 123 45 67"),
    ("AT", "Áo", "43", [10, 11, 12, 13], None, "664 123456"),
    ("SE", "Thụy Điển", "46", [7, 8, 9], None, "70 123 45 67"),
    ("NO", "Na Uy", "47", [8], None, "406 12 345"),
    ("DK", "Đan Mạch", "45", [8], None, "32 12 34 56"),
    ("FI", "Phần Lan", "358", [9, 10], None, "41 2345678"),
    ("PL", "Ba Lan", "48", [9], None, "512 345 678"),
    ("CZ", "Séc", "420", [9], None, "601 123 456"),
    ("HU", "Hungary", "36", [9], None, "20 123 4567"),
    ("RO", "Romania", "40", [9], None, "712 034 567"),
    ("GR", "Hy Lạp", "30", [10], None, "691 234 5678"),
    ("RU", "Nga", "7", [10], None, "912 345 67 89"),
    ("UA", "Ukraina", "380", [9], None, "50 123 4567"),
    ("BY", "Belarus", "375", [9], None, "29 491 1911"),
    ("KZ", "Kazakhstan", "7", [10], None, "771 000 9998"),
    ("AU", "Úc", "61", [9], None, "412 345 678"),
    ("NZ", "New Zealand", "64", [8, 9, 10], None, "21 123 4567"),
    ("EG", "Ai Cập", "20", [10], None, "100 123 4567"),
    ("ZA", "Nam Phi", "27", [9], None, "71 123 4567"),
    ("NG", "Nigeria", "234", [10], None, "802 123 4567"),
    ("KE", "Kenya", "254", [9], None, "712 123456"),
    ("MA", "Ma Rốc", "212", [9], None, "650 123456"),
]

BY_ISO = {c[0]: c for c in COUNTRIES}


def for_template():
    """Du lieu dua sang trang (json_script)."""
    return [{"iso": iso, "name": name, "dial": dial, "len": lens, "mobile": pat or "", "ex": ex}
            for iso, name, dial, lens, pat, ex in COUNTRIES]


def normalize(raw, iso=""):
    """Tra ve (so_E164, loi). raw co the la '+84912345678' hoac '0912 345 678' (kem iso)."""
    s = re.sub(r"[\s.\-()]", "", raw or "")
    if s.startswith("00"):
        s = "+" + s[2:]
    if not s:
        return "", "Vui lòng nhập số điện thoại."
    if not re.fullmatch(r"\+?\d+", s):
        return "", "Số điện thoại chỉ gồm chữ số."
    if s.startswith("+"):
        digits = s[1:]
        c = BY_ISO.get(iso.upper()) if iso else None
        if c and not digits.startswith(c[2]):
            c = None
        if not c:  # tu nhan dien theo ma quoc gia dai nhat
            for cand in sorted(COUNTRIES, key=lambda x: -len(x[2])):
                if digits.startswith(cand[2]):
                    c = cand
                    break
        if not c:
            return "", "Mã quốc gia không được hỗ trợ."
        nsn = digits[len(c[2]):]
    else:
        c = BY_ISO.get((iso or "VN").upper())
        if not c:
            return "", "Vui lòng chọn quốc gia."
        nsn = s
    iso_, name, dial, lens, pat, ex = c
    if nsn.startswith("0") and iso_ != "IT":  # bo so 0 dau (vd 0912... -> 912...)
        nsn = nsn[1:]
    if len(nsn) not in lens or (pat and not re.fullmatch(pat, nsn)):
        if iso_ == "VN":
            return "", "Số điện thoại Việt Nam không hợp lệ. Nhập 10 số, ví dụ 0912345678."
        return "", "Số điện thoại %s không hợp lệ (ví dụ: +%s %s)." % (name, dial, ex)
    return "+" + dial + nsn, ""


def display(e164):
    """'+84912345678' -> '+84 912345678 (Việt Nam)' de hien thi cho giao vu."""
    if not e164 or not e164.startswith("+"):
        return e164 or ""
    digits = e164[1:]
    for c in sorted(COUNTRIES, key=lambda x: -len(x[2])):
        if digits.startswith(c[2]):
            return "+%s %s" % (c[2], digits[len(c[2]):])
    return e164
