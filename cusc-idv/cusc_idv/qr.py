"""Doc ma QR tren mat truoc CCCD gan chip (chay tren MAY CHU).

Thu vien doc QR (theo thu tu uu tien):
  1. zxing-cpp  : nhe, khong phu thuoc numpy, doc tot anh mo/nghieng/QR nho
  2. OpenCV     : du phong neu co cai

zxing-cpp duoc cai vao thu muc vendor/ nam trong code plugin (thu muc duoc mount
tu may that), nen KHONG bi mat khi container LMS duoc tao lai.

Noi dung QR (phan cach bang |):
  so CCCD | so CMND cu | ho ten | ngay sinh (ddmmyyyy) | gioi tinh | dia chi | ngay cap (ddmmyyyy)
"""
import io
import logging
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

log = logging.getLogger(__name__)

VENDOR_DIR = Path(__file__).resolve().parent.parent / "vendor"
if VENDOR_DIR.is_dir() and str(VENDOR_DIR) not in sys.path:
    sys.path.insert(0, str(VENDOR_DIR))

MAX_SIDE = 2000


def _zxing():
    try:
        import zxingcpp  # pylint: disable=import-outside-toplevel
        return zxingcpp
    except ImportError:
        return None


def _opencv():
    try:
        import cv2  # pylint: disable=import-outside-toplevel
        import numpy  # noqa: F401  pylint: disable=import-outside-toplevel,unused-import
        return cv2
    except ImportError:
        return None


def engine_name():
    """Ten thu vien doc QR dang dung (de kiem tra)."""
    if _zxing():
        return "zxing-cpp"
    if _opencv():
        return "opencv"
    return None


def opencv_available():
    """Giu ten cu cho tuong thich: co thu vien doc QR tren may chu hay khong."""
    return engine_name() is not None


def _candidates(img):
    """Ca anh + goc tren ben phai (vi tri QR tren CCCD), phong to 2 lan."""
    w, h = img.size
    yield img
    corner = img.crop((int(w * 0.5), 0, w, int(h * 0.6)))
    yield corner
    yield corner.resize((corner.width * 2, corner.height * 2))


def _read_with_zxing(zx, image_bytes):
    from PIL import Image  # pylint: disable=import-outside-toplevel
    img = Image.open(io.BytesIO(image_bytes)).convert("L")
    if max(img.size) > MAX_SIDE * 2:
        img.thumbnail((MAX_SIDE * 2, MAX_SIDE * 2))
    for cand in _candidates(img):
        for res in zx.read_barcodes(cand):
            if res.text:
                return res.text
    return None


def _read_with_opencv(cv2, image_bytes):
    import numpy as np  # pylint: disable=import-outside-toplevel
    img = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_GRAYSCALE)
    if img is None:
        return None
    h, w = img.shape
    if max(h, w) > MAX_SIDE:
        k = MAX_SIDE / max(h, w)
        img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        h, w = img.shape
    for region in (img, img[0:int(h * 0.6), int(w * 0.5):w]):
        for scale in (1, 2, 3):
            im = region if scale == 1 else cv2.resize(region, None, fx=scale, fy=scale,
                                                       interpolation=cv2.INTER_CUBIC)
            data, _, _ = cv2.QRCodeDetector().detectAndDecode(im)
            if data:
                return data
    return None


def read_qr(image_bytes):
    """Tra ve chuoi trong ma QR, hoac None neu khong doc duoc."""
    zx = _zxing()
    if zx:
        try:
            data = _read_with_zxing(zx, image_bytes)
            if data:
                return data
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC IDV: loi khi doc QR bang zxing-cpp")
    cv2 = _opencv()
    if cv2:
        try:
            return _read_with_opencv(cv2, image_bytes)
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC IDV: loi khi doc QR bang OpenCV")
    if not zx and not cv2:
        log.error("CUSC IDV: chua cai thu vien doc QR (zxing-cpp hoac OpenCV)")
    return None


def _ddmmyyyy(value):
    if not re.fullmatch(r"\d{8}", value or ""):
        return None
    try:
        return date(int(value[4:]), int(value[2:4]), int(value[:2]))
    except ValueError:
        return None


def parse_cccd(data):
    """Tach chuoi QR thanh dict thong tin. Sai dinh dang -> None."""
    parts = [p.strip() for p in (data or "").split("|")]
    if len(parts) < 4 or not re.fullmatch(r"\d{12}", parts[0]):
        return None
    birth = _ddmmyyyy(parts[3])
    if not birth:
        return None
    return {
        "id_number": parts[0],
        "full_name": " ".join(parts[2].split()),
        "date_of_birth": birth,
        "gender": parts[4] if len(parts) > 4 else "",
        "address": parts[5] if len(parts) > 5 else "",
        "issue_date": _ddmmyyyy(parts[6]) if len(parts) > 6 else None,
    }


def norm_name(name):
    """So sanh ho ten: giu dau, khong phan biet hoa thuong, bo khoang trang thua."""
    return " ".join(unicodedata.normalize("NFC", name or "").split()).casefold()
