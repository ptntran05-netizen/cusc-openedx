import base64
import io
import logging

import qrcode
from django.urls import NoReverseMatch, reverse
from openedx_filters import PipelineStep

from . import services

log = logging.getLogger(__name__)


def make_qr_data_uri(url):
    """Tao anh QR (PNG, data URI) tu duong dan xac thuc."""
    if not url:
        return None
    qr = qrcode.QRCode(version=2, box_size=4, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def is_preview(context):
    """Preview trong Studio dung chung chi tam, chua luu (khong co pk), verify_uuid ngau nhien."""
    certificate = context.get("user_certificate")
    return certificate is None or getattr(certificate, "pk", None) is None


def luu_url(ma):
    try:
        return reverse("cusc_cert:luu_vi_tri", kwargs={"ma": ma})
    except NoReverseMatch:
        return "/api/cusc-cert/v1/phoi/%s/vi-tri/" % ma


class AddCertificateQrCode(PipelineStep):
    """
    CertificateRenderStarted: them certificate_verify_url (share_url cua Open edX)
    va certificate_qr_data_uri. Preview: ca hai la None, khong sinh QR/URL gia.
    """

    def run_filter(self, context, custom_template, **kwargs):  # pylint: disable=arguments-differ
        if is_preview(context):
            context["certificate_verify_url"] = None
            context["certificate_qr_data_uri"] = None
        else:
            verify_url = context.get("share_url")
            context["certificate_verify_url"] = verify_url
            try:
                context["certificate_qr_data_uri"] = make_qr_data_uri(verify_url)
            except Exception:  # pylint: disable=broad-except
                log.exception("CUSC QR: khong tao duoc QR cho %s", verify_url)
                context["certificate_qr_data_uri"] = None
        return {"context": context, "custom_template": custom_template}


class AddCuscLayout(PipelineStep):
    """
    CertificateRenderStarted: them context["cusc_layout"] = phoi + vi tri cho template CUSC.

    - Chung chi da cap: dung phien ban phoi da ghim luc cap (doi phoi sau nay khong anh huong).
      Chua ghim (cap truoc khi cai plugin) thi ghim phien ban hien tai ngay luc nay.
    - Preview: phien ban hien tai cua phoi gan cho template dang duoc chon (khong ghim).
    - Khong co phoi nao: cusc_layout = None, template dung vi tri mac dinh.
    """

    def run_filter(self, context, custom_template, **kwargs):  # pylint: disable=arguments-differ
        layout = None
        try:
            template_id = getattr(custom_template, "id", None)
            hien_tai = services.phien_ban_hien_tai_cho_template(template_id)
            pb = hien_tai
            if not is_preview(context):
                uuid = getattr(context.get("user_certificate"), "verify_uuid", "") or ""
                pb = services.phien_ban_da_ghim(uuid) or services.ghim_chung_chi(uuid, hien_tai)
            if pb is not None:
                mau = pb.mau
                layout = {
                    "ma": mau.ma,
                    "ten": mau.ten,
                    "phien_ban": pb.so,
                    "anh": pb.anh_slug,
                    "vi_tri": pb.vi_tri or {},
                    "la_hien_tai": bool(mau.phien_ban_hien_tai_id == pb.id),
                    "phien_ban_hien_tai": hien_tai.so if (hien_tai is not None and hien_tai.mau_id == mau.id) else None,
                    "luu_url": luu_url(mau.ma),
                }
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC layout: khong doc duoc phoi")
            layout = None
        context["cusc_layout"] = layout
        return {"context": context, "custom_template": custom_template}
