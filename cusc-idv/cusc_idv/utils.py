from datetime import timezone as dt_timezone
from zoneinfo import ZoneInfo

from django.utils import timezone

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


def vn_datetime(value):
    """Doi gio UTC sang gio Viet Nam, dang 11/10/2026 18:53."""
    if not value:
        return None
    if timezone.is_naive(value):
        value = timezone.make_aware(value, dt_timezone.utc)
    return timezone.localtime(value, VN_TZ).strftime("%d/%m/%Y %H:%M")


def vn_date(value):
    """Ngay dang 06/05/2004."""
    return value.strftime("%d/%m/%Y") if value else None
