"""Nut "Cap chung chi": hoc vien bam -> chua xac thuc thi chuyen sang trang xac thuc CCCD,
da xac thuc thi he thong cap chung chi cho khoa hoc da dat.

  /api/cusc-idv/chung-chi/?khoa=<ma khoa hoc>
"""
import logging
from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse

from .congrats import mark_seen
from .models import IdentitySubmission
from .ui import site_context

log = logging.getLogger(__name__)


def _is_verified(user):
    from lms.djangoapps.verify_student.services import IDVerificationService
    return IDVerificationService.user_is_verified(user)


def _course_info(user, key):
    """Ten khoa hoc, da ghi danh chua, diem hien tai, da dat chua."""
    from common.djangoapps.student.models import CourseEnrollment
    from lms.djangoapps.grades.api import CourseGradeFactory
    from openedx.core.djangoapps.content.course_overviews.models import CourseOverview

    info = {"name": str(key), "enrolled": CourseEnrollment.is_enrolled(user, key),
            "percent": 0, "passed": False}
    try:
        info["name"] = CourseOverview.get_from_id(key).display_name
    except Exception:  # pylint: disable=broad-except
        pass
    if info["enrolled"]:
        grade = CourseGradeFactory().read(user, course_key=key)
        info["percent"] = round((grade.percent or 0) * 100)
        info["passed"] = bool(grade.passed)
    return info


def _certificate(user, key):
    """Chung chi da cap (status, link xem) hoac None."""
    from lms.djangoapps.certificates.api import get_certificate_url
    from lms.djangoapps.certificates.models import GeneratedCertificate

    cert = GeneratedCertificate.certificate_for_student(user, key)
    if not cert:
        return None
    url = None
    if cert.status == "downloadable":
        try:
            url = get_certificate_url(user_id=user.id, course_id=key, uuid=cert.verify_uuid)
        except Exception:  # pylint: disable=broad-except
            url = None
    return {"status": cert.status, "url": url}


def _congrats(user, key):
    """Loi chuc mung: ho ten theo CCCD; first=True neu la lan dau xem (hien phao giay)."""
    approved = IdentitySubmission.objects.filter(
        user=user, status=IdentitySubmission.STATUS_APPROVED).order_by("-reviewed_at").first()
    name = (approved.full_name if approved else "") or getattr(getattr(user, "profile", None), "name", "") \
        or user.username
    return {"congrats_name": name, "congrats_first": mark_seen(user, key)}


@login_required
def certificate_request(request):
    from opaque_keys import InvalidKeyError
    from opaque_keys.edx.keys import CourseKey

    # Dau "+" trong ma khoa hoc bi trinh duyet doi thanh dau cach -> doi lai
    raw = (request.GET.get("khoa") or "").strip().replace(" ", "+")
    try:
        key = CourseKey.from_string(raw)
    except InvalidKeyError:
        ctx = site_context(request)
        ctx.update({"username": request.user.username, "state": "bad_course"})
        return render(request, "cusc_idv/cert_request.html", ctx, status=400)

    user = request.user
    ctx = site_context(request)
    ctx.update({"username": user.username, "course_key": str(key)})
    ctx.update(_course_info(user, key))
    course_url = f"/courses/{key}/progress"
    ctx["course_url"] = course_url

    if not ctx["enrolled"]:
        ctx["state"] = "not_enrolled"
        return render(request, "cusc_idv/cert_request.html", ctx)

    cert = _certificate(user, key)
    if cert and cert["status"] == "downloadable":
        ctx.update(state="issued", cert=cert, **_congrats(user, key))
        return render(request, "cusc_idv/cert_request.html", ctx)

    if not ctx["passed"]:
        ctx["state"] = "not_passed"
        return render(request, "cusc_idv/cert_request.html", ctx)

    # Da dat diem nhung chua xac thuc -> bat buoc xac thuc danh tinh truoc
    if not _is_verified(user):
        return redirect(reverse("cusc_idv:verify_page") + "?" + urlencode({"khoa": str(key)}))

    # Da xac thuc -> cap chung chi
    from lms.djangoapps.certificates.generation_handler import generate_certificate_task
    try:
        generate_certificate_task(user, key)
    except Exception:  # pylint: disable=broad-except
        log.exception("CUSC IDV: loi khi cap chung chi %s cho %s", key, user.username)
    cert = _certificate(user, key)
    if cert and cert["status"] == "downloadable":
        ctx.update(state="issued", cert=cert, **_congrats(user, key))
    else:
        approved = IdentitySubmission.objects.filter(
            user=user, status=IdentitySubmission.STATUS_APPROVED).first()
        ctx.update(state="processing", cert=cert, verified_name=approved.full_name if approved else "")
    return render(request, "cusc_idv/cert_request.html", ctx)
