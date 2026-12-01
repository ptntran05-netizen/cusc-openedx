import json

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from . import services
from .models import MauPhoi, PhienBanPhoi
from .vi_tri import ViTriKhongHopLe, lam_sach


@require_POST
def luu_vi_tri(request, ma):
    """Luu vi tri tu che do ?chinh=1: tao phien ban moi cho mau phoi (chi nhan vien)."""
    user = request.user
    if not (user.is_authenticated and user.is_staff):
        return JsonResponse({"ok": False, "loi": "Chỉ nhân viên (staff) được lưu vị trí."}, status=403)
    mau = get_object_or_404(MauPhoi, ma=ma)
    try:
        du_lieu = json.loads(request.body.decode("utf-8") or "{}")
        vi_tri = lam_sach(du_lieu.get("vi_tri"))
    except (ValueError, ViTriKhongHopLe) as loi:
        return JsonResponse({"ok": False, "loi": "Vị trí không hợp lệ: %s" % loi}, status=400)
    goc = mau.phien_ban_hien_tai
    tu = du_lieu.get("tu_phien_ban")
    if tu:
        goc = PhienBanPhoi.objects.filter(mau=mau, so=tu).first() or goc
    if goc is None:
        return JsonResponse({"ok": False, "loi": "Mẫu phôi chưa có phiên bản nào (chưa có ảnh)."}, status=400)
    pb = services.tao_phien_ban(
        mau, goc.anh_slug, vi_tri, nguoi=user.get_username(), ghi_chu="Lưu từ chế độ chỉnh (từ phiên bản %s)" % goc.so,
    )
    return JsonResponse({"ok": True, "ma": mau.ma, "phien_ban": pb.so})
