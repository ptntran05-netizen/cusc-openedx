"""Chuc mung hoc vien khi nhan chung chi.

- Email chuc mung: gui 1 lan cho moi (hoc vien, khoa hoc), ngay khi chung chi chuyen sang "downloadable"
  (bat ky cach cap nao: bam nut, Giao vu duyet, tu dong khi dat diem...).
- Man hinh chuc mung (phao giay): hien lan dau hoc vien mo trang Cap chung chi sau khi duoc cap.
Bang ghi nhan: cusc_idv_certificatecongrats (de khong gui trung).
"""
import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db import transaction
from django.utils import timezone
from django.utils.html import escape

log = logging.getLogger(__name__)


def _record(user, course_key):
    from .models import CertificateCongrats  # pylint: disable=import-outside-toplevel
    obj, _ = CertificateCongrats.objects.get_or_create(user=user, course_id=str(course_key))
    return obj


def mark_seen(user, course_key):
    """Tra ve True neu day la LAN DAU hoc vien xem man hinh chuc mung cua khoa nay."""
    from .models import CertificateCongrats  # pylint: disable=import-outside-toplevel
    try:
        rec = _record(user, course_key)
        return bool(CertificateCongrats.objects.filter(pk=rec.pk, seen_at__isnull=True)
                    .update(seen_at=timezone.now()))
    except Exception:  # pylint: disable=broad-except
        log.exception("CUSC IDV: khong ghi nhan duoc man hinh chuc mung %s %s", user, course_key)
        return False


def cert_info(user, course_key):
    """Ho ten (theo CCCD), ten khoa hoc, link chung chi."""
    from opaque_keys.edx.keys import CourseKey  # pylint: disable=import-outside-toplevel
    from lms.djangoapps.certificates.models import GeneratedCertificate  # pylint: disable=import-outside-toplevel
    from openedx.core.djangoapps.content.course_overviews.models import CourseOverview  # pylint: disable=import-outside-toplevel
    from .models import IdentitySubmission  # pylint: disable=import-outside-toplevel

    key = CourseKey.from_string(str(course_key))
    try:
        course_name = CourseOverview.get_from_id(key).display_name
    except Exception:  # pylint: disable=broad-except
        course_name = str(key)
    approved = (IdentitySubmission.objects.filter(user=user, status=IdentitySubmission.STATUS_APPROVED)
                .order_by("-reviewed_at").first())
    name = (approved.full_name if approved else "") or getattr(getattr(user, "profile", None), "name", "") \
        or user.username
    cert = GeneratedCertificate.certificate_for_student(user, key)
    lms = str(getattr(settings, "LMS_ROOT_URL", "")).rstrip("/")
    url = f"{lms}/certificates/{cert.verify_uuid}" if cert and cert.verify_uuid else ""
    return {"name": name, "course_name": course_name, "url": url}


def build_email(info):
    org = settings.CUSC_IDV_ORG_NAME
    platform = getattr(settings, "PLATFORM_NAME", "Open edX")
    subject = f"🎉 Chúc mừng bạn đã nhận chứng chỉ: {info['course_name']}"
    text = (
        f"Chào {info['name']},\n\n"
        f"Chúc mừng bạn đã hoàn thành khóa học \"{info['course_name']}\" và được cấp chứng chỉ trên {platform}.\n\n"
        f"Xem chứng chỉ: {info['url']}\n\n"
        "Chứng chỉ ghi họ tên đã xác thực theo CCCD và có mã QR để kiểm tra tính xác thực.\n"
        "Chúc bạn tiếp tục gặt hái nhiều thành công!\n\n"
        f"Trân trọng,\n{org}\n"
    )
    e = {k: escape(v) for k, v in info.items()}
    button = (f'<p style="margin:26px 0"><a href="{e["url"]}" style="background:#9D0054;color:#ffffff;'
              'padding:13px 26px;border-radius:10px;text-decoration:none;font-weight:600;display:inline-block">'
              'Xem chứng chỉ</a></p>') if info["url"] else ""
    html = f"""<!DOCTYPE html><html lang="vi"><body style="margin:0;background:#f4f6f9;font-family:Arial,Helvetica,sans-serif;color:#1f2933">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f6f9;padding:28px 12px"><tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-radius:14px;overflow:hidden;border:1px solid #e3e7ee">
<tr><td style="background:linear-gradient(90deg,#0d4f9e,#14b37d);background-color:#0d4f9e;padding:30px 28px;color:#ffffff;text-align:center">
<div style="font-size:44px;line-height:1">🎓</div>
<h1 style="margin:12px 0 0;font-size:24px">Chúc mừng {e['name']}!</h1></td></tr>
<tr><td style="padding:28px;font-size:15px;line-height:1.6;text-align:center">
<p style="margin:0 0 10px">Bạn đã hoàn thành khóa học</p>
<p style="margin:0 0 14px;font-size:19px;font-weight:700;color:#0A3055">{e['course_name']}</p>
<p style="margin:0">và được cấp chứng chỉ trên {escape(platform)}.</p>
{button}
<p style="margin:0;color:#6b7280;font-size:13px">Chứng chỉ ghi họ tên đã xác thực theo CCCD và có mã QR để kiểm tra tính xác thực.</p>
</td></tr>
<tr><td style="padding:18px 28px;border-top:1px solid #e3e7ee;color:#6b7280;font-size:13px;text-align:center">
Chúc bạn tiếp tục gặt hái nhiều thành công!<br>{escape(org)}</td></tr>
</table></td></tr></table></body></html>"""
    return subject, text, html


def send_congrats_email(rec_id):
    from .models import CertificateCongrats  # pylint: disable=import-outside-toplevel
    # Chi 1 tien trinh "chiem" duoc ban ghi -> khong gui trung
    if not CertificateCongrats.objects.filter(pk=rec_id, emailed_at__isnull=True).update(emailed_at=timezone.now()):
        return
    rec = CertificateCongrats.objects.select_related("user").get(pk=rec_id)
    user = rec.user
    if not user.email:
        return
    try:
        info = cert_info(user, rec.course_id)
        subject, text, html = build_email(info)
        msg = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [user.email])
        msg.attach_alternative(html, "text/html")
        msg.send()
        log.info("CUSC IDV: da gui email chuc mung chung chi %s cho %s", rec.course_id, user.username)
    except Exception:  # pylint: disable=broad-except
        CertificateCongrats.objects.filter(pk=rec_id).update(emailed_at=None)   # lan sau gui lai
        log.exception("CUSC IDV: KHONG gui duoc email chuc mung %s cho %s", rec.course_id, user.username)


def on_cert_awarded(sender, user=None, course_key=None, status=None, **kwargs):  # pylint: disable=unused-argument
    """Nhan tin hieu COURSE_CERT_AWARDED cua Open edX (chung chi da cap)."""
    if user is None or course_key is None or status != "downloadable":
        return
    if not getattr(settings, "CUSC_IDV_CONGRATS_EMAIL", True):
        return
    try:
        rec = _record(user, course_key)
    except Exception:  # pylint: disable=broad-except
        log.exception("CUSC IDV: khong ghi nhan duoc chung chi %s cua %s", course_key, user)
        return
    if rec.emailed_at:
        return
    transaction.on_commit(lambda: send_congrats_email(rec.pk))
