import logging

from django.db import IntegrityError, transaction
from django.db.models import Max

from .models import MauPhoi, PhienBanPhoi, PhoiChungChi, PhoiTheoTemplate

log = logging.getLogger(__name__)


def mau_cho_template(template_id):
    """Mau phoi gan cho CertificateTemplate; chua gan thi dung phoi mac dinh; khong co thi None."""
    if template_id:
        gan = PhoiTheoTemplate.objects.select_related("mau").filter(certificate_template_id=template_id).first()
        if gan:
            return gan.mau
    return MauPhoi.objects.filter(la_mac_dinh=True).first()


def tao_phien_ban(mau, anh_slug, vi_tri, nguoi="", ghi_chu=""):
    """Tao phien ban moi (so tang dan) va dat lam phien ban hien tai cua mau."""
    with transaction.atomic():
        mau = MauPhoi.objects.select_for_update().get(pk=mau.pk)
        so = (mau.phien_ban.aggregate(m=Max("so"))["m"] or 0) + 1
        pb = PhienBanPhoi.objects.create(
            mau=mau, so=so, anh_slug=anh_slug, vi_tri=vi_tri or {}, tao_boi=nguoi or "", ghi_chu=ghi_chu or "",
        )
        mau.phien_ban_hien_tai = pb
        mau.save(update_fields=["phien_ban_hien_tai"])
    return pb


def ghim_chung_chi(verify_uuid, phien_ban):
    """Ghi phien ban phoi cho chung chi (chi ghi lan dau). Tra ve phien ban da ghim."""
    if not verify_uuid or phien_ban is None:
        return phien_ban
    try:
        with transaction.atomic():
            ban_ghi, _ = PhoiChungChi.objects.get_or_create(
                verify_uuid=verify_uuid, defaults={"phien_ban": phien_ban},
            )
    except IntegrityError:
        ban_ghi = PhoiChungChi.objects.get(verify_uuid=verify_uuid)
    return ban_ghi.phien_ban


def phien_ban_da_ghim(verify_uuid):
    if not verify_uuid:
        return None
    ban_ghi = PhoiChungChi.objects.select_related("phien_ban__mau").filter(verify_uuid=verify_uuid).first()
    return ban_ghi.phien_ban if ban_ghi else None


def phien_ban_hien_tai_cho_template(template_id):
    mau = mau_cho_template(template_id)
    if mau and mau.phien_ban_hien_tai_id:
        return PhienBanPhoi.objects.select_related("mau").get(pk=mau.phien_ban_hien_tai_id)
    return None
