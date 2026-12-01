"""Cac rang buoc nghiep vu cua xac thuc danh tinh.

- Mot tai khoan chi duoc xac thuc bang MOT so CCCD.
- Mot so CCCD chi duoc dung cho MOT tai khoan.
- Hoc vien phai du tuoi toi thieu (mac dinh 16, theo Nghi dinh 13/2023 ve du lieu tre em).
"""
from datetime import date

from django.conf import settings

from .models import IdentitySubmission


class CccdBindingError(Exception):
    """Vi pham rang buoc nghiep vu."""


def check_cccd_binding(user, id_number):
    """Tra ve thong bao loi (chuoi) neu vi pham, None neu hop le."""
    own = (IdentitySubmission.objects
           .filter(user=user, status=IdentitySubmission.STATUS_APPROVED)
           .exclude(id_number=id_number)
           .first())
    if own:
        return (f"Tài khoản của bạn đã được xác thực với CCCD {own.masked_id()}. "
                "Không thể xác thực bằng một CCCD khác.")

    used = (IdentitySubmission.objects
            .filter(id_number=id_number,
                    status__in=[IdentitySubmission.STATUS_PENDING, IdentitySubmission.STATUS_APPROVED])
            .exclude(user=user)
            .exists())
    if used:
        return ("Số CCCD này đã được dùng để xác thực cho một tài khoản khác. "
                "Nếu đây là CCCD của bạn, vui lòng liên hệ CUSC để được hỗ trợ.")
    return None


def age_on(birth, today=None):
    today = today or date.today()
    return today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))


def check_age(birth):
    min_age = getattr(settings, "CUSC_IDV_MIN_AGE", 16)
    if birth and age_on(birth) < min_age:
        return (f"Học viên dưới {min_age} tuổi cần có sự đồng ý của cha mẹ hoặc người giám hộ. "
                "Vui lòng liên hệ CUSC để được hỗ trợ.")
    return None


def ensure_can_approve(submission):
    """Kiem tra lan cuoi truoc khi duyet."""
    msg = check_cccd_binding(submission.user, submission.id_number) or check_age(submission.date_of_birth)
    if msg:
        raise CccdBindingError(msg)
