import re
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageOps
from rest_framework import serializers

from . import qr
from .models import IdentitySubmission
from .rules import check_age, check_cccd_binding
from .utils import vn_date, vn_datetime

ALLOWED_FORMATS = {"JPEG", "MPO", "PNG", "WEBP"}
MIN_SIDE = 300            # anh qua nho thi khong doc duoc CCCD
MAX_PIXELS = 25_000_000   # chan anh "bom" giai nen (~25 megapixel)

QR_UNREADABLE = ("Không đọc được mã QR trên mặt trước CCCD. Hãy chụp rõ nét, đủ sáng, "
                 "không lóa, thấy rõ mã QR ở góc trên bên phải thẻ.")
QR_INVALID = "Mã QR trên ảnh không phải mã QR của CCCD."


def shrink_image(cf):
    """Thu nho anh truoc khi luu: canh dai nhat <= CUSC_IDV_STORE_MAX_SIDE (mac dinh 2000px), JPG chat luong 85."""
    side = int(getattr(settings, "CUSC_IDV_STORE_MAX_SIDE", 2000) or 0)
    cf.seek(0)
    img = Image.open(cf)
    img.load()
    if side and max(img.size) > side:
        img.thumbnail((side, side), getattr(Image, "Resampling", Image).LANCZOS)
    out = BytesIO()
    img.convert("RGB").save(out, format="JPEG", quality=85, optimize=True)
    return ContentFile(out.getvalue(), name="image.jpg")


def clean_image(f, shrink=True):
    """Kiem tra file la anh that, xoay dung chieu, xoa EXIF/GPS, luu lai thanh JPG sach.

    shrink=False: giu do phan giai goc (de doc ma QR tren mat truoc), thu nho sau khi doc xong.
    """
    max_mb = settings.CUSC_IDV_MAX_UPLOAD_MB
    if f.size > max_mb * 1024 * 1024:
        raise serializers.ValidationError(f"Ảnh tối đa {max_mb}MB.")
    try:
        probe = Image.open(f)
        probe.verify()           # file doi duoi thanh .jpg se loi o day
        f.seek(0)
        img = Image.open(f)
        img.load()
    except Exception:  # pylint: disable=broad-except
        raise serializers.ValidationError("File không phải ảnh hợp lệ.")  # pylint: disable=raise-missing-from

    if img.format not in ALLOWED_FORMATS:
        raise serializers.ValidationError("Chỉ chấp nhận ảnh JPG, PNG hoặc WEBP.")
    if img.width * img.height > MAX_PIXELS:
        raise serializers.ValidationError("Ảnh có độ phân giải quá lớn.")
    if min(img.size) < MIN_SIDE:
        raise serializers.ValidationError("Ảnh quá nhỏ hoặc mờ, vui lòng chụp rõ hơn.")

    img = ImageOps.exif_transpose(img).convert("RGB")
    out = BytesIO()
    img.save(out, format="JPEG", quality=92)
    cf = ContentFile(out.getvalue(), name="image.jpg")
    return shrink_image(cf) if shrink else cf


def read_cccd_from_file(f):
    """Doc chuoi QR tu file anh (da qua clean_image)."""
    f.seek(0)
    data = qr.read_qr(f.read())
    f.seek(0)
    return data


class SubmissionCreateSerializer(serializers.ModelSerializer):
    """Hoc vien CHI gui duoc cac truong nay - khong co trang thai."""

    class Meta:
        model = IdentitySubmission
        fields = ["full_name", "id_number", "date_of_birth", "phone_number", "id_front", "id_back", "portrait"]
        extra_kwargs = {"phone_number": {"required": True, "allow_blank": False, "max_length": 30, "error_messages": {
            "required": "Vui lòng nhập số điện thoại.", "blank": "Vui lòng nhập số điện thoại."}}}

    def validate_phone_number(self, value):
        """So di dong nhieu quoc gia. Luu theo chuan E.164, vd +84912345678."""
        from .phone_countries import normalize
        phone, err = normalize(value, "VN")
        if err:
            raise serializers.ValidationError(err)
        return phone

    def validate_full_name(self, value):
        value = " ".join(value.split())
        if len(value) < 3:
            raise serializers.ValidationError("Họ tên không hợp lệ.")
        return value

    def validate_id_number(self, value):
        if not re.fullmatch(r"\d{12}", value or ""):
            raise serializers.ValidationError("Số CCCD phải gồm đúng 12 chữ số.")
        return value

    def validate_id_front(self, value):
        return clean_image(value, shrink=False)   # doc QR o do phan giai goc, thu nho trong validate()

    def validate_id_back(self, value):
        return clean_image(value)

    def validate_portrait(self, value):
        return clean_image(value)

    def validate(self, attrs):
        attrs = self._validate_qr(attrs)
        attrs["id_front"] = shrink_image(attrs["id_front"])   # doc QR xong moi thu nho de luu
        return attrs

    def _validate_qr(self, attrs):
        """May chu tu doc QR tren anh mat truoc, doi chieu thong tin. Sai -> khong cho nop."""
        raw = read_cccd_from_file(attrs["id_front"])
        if not raw:
            if settings.CUSC_IDV_REQUIRE_QR:
                raise serializers.ValidationError({"id_front": QR_UNREADABLE})
            self._check_rules(attrs["id_number"], attrs["date_of_birth"])
            return attrs   # tat bat buoc QR -> de nguoi duyet doi chieu tay

        info = qr.parse_cccd(raw)
        if not info:
            raise serializers.ValidationError({"id_front": QR_INVALID})

        errors = {}
        if info["id_number"] != attrs["id_number"]:
            errors["id_number"] = "Số CCCD không khớp với thẻ."
        if qr.norm_name(info["full_name"]) != qr.norm_name(attrs["full_name"]):
            errors["full_name"] = "Họ tên không khớp với thẻ CCCD."
        if info["date_of_birth"] != attrs["date_of_birth"]:
            errors["date_of_birth"] = "Ngày sinh không khớp với thẻ CCCD."
        if errors:
            raise serializers.ValidationError(errors)

        self._check_rules(attrs["id_number"], attrs["date_of_birth"])
        attrs["full_name"] = info["full_name"]   # dung dung ho ten in tren the
        return attrs

    def _check_rules(self, id_number, birth):
        """1 tai khoan - 1 CCCD, 1 CCCD - 1 tai khoan, du tuoi."""
        msg = check_age(birth)
        if msg:
            raise serializers.ValidationError({"date_of_birth": msg})
        request = self.context.get("request")
        if request is not None:
            msg = check_cccd_binding(request.user, id_number)
            if msg:
                raise serializers.ValidationError({"id_number": msg})


class SubmissionStatusSerializer(serializers.ModelSerializer):
    """Hoc vien CHI XEM trang thai - tat ca truong deu read-only."""
    id_number = serializers.CharField(source="masked_id", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    date_of_birth = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()
    reviewed_at = serializers.SerializerMethodField()
    ma_ho_so = serializers.CharField(read_only=True)
    anh = serializers.SerializerMethodField()

    class Meta:
        model = IdentitySubmission
        fields = [
            "id", "ma_ho_so", "anh", "full_name", "id_number", "date_of_birth", "status", "status_display",
            "reject_reason", "created_at", "reviewed_at",
        ]
        read_only_fields = fields

    def get_date_of_birth(self, obj):
        return vn_date(obj.date_of_birth)

    def get_anh(self, obj):
        """Duong dan 3 anh (xem qua /api/cusc-idv/v1/image/..., co kiem tra quyen)."""
        from django.urls import reverse  # pylint: disable=import-outside-toplevel
        return {f: reverse("cusc_idv:image", args=[obj.pk, f])
                for f in ("id_front", "id_back", "portrait") if getattr(obj, f)}

    def get_created_at(self, obj):
        return vn_datetime(obj.created_at)

    def get_reviewed_at(self, obj):
        return vn_datetime(obj.reviewed_at)
