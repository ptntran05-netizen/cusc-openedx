from zoneinfo import ZoneInfo

from django.http import HttpResponseRedirect, JsonResponse
from django.utils import timezone

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
CUSC_VERIFY_URL = "/api/cusc-idv/xac-thuc/"


class AdminVietnamTimezoneMiddleware:
    """Trang /admin/ hien thi va nhap thoi gian theo gio Viet Nam (database van luu UTC)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/admin/"):
            timezone.activate(VN_TZ)
            try:
                return self.get_response(request)
            finally:
                timezone.deactivate()
        return self.get_response(request)


class BlockLegacyIdVerificationMiddleware:
    """A6: chan luong xac minh cu cua Open edX (/verify_student/...).
    - Gui du lieu (POST...) -> 403
    - Mo trang (GET)        -> chuyen sang trang xac thuc CUSC
    - Rieng /verify_student/status/ van cho doc (mot so trang Open edX goi toi)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if path.startswith("/verify_student/") and not path.startswith("/verify_student/status"):
            if request.method not in ("GET", "HEAD"):
                return JsonResponse(
                    {"detail": "Luồng xác minh này đã bị tắt. Vui lòng dùng trang Xác thực danh tính của CUSC."},
                    status=403)
            return HttpResponseRedirect(CUSC_VERIFY_URL)
        return self.get_response(request)
