import logging
import mimetypes
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from edx_rest_framework_extensions.auth.jwt.authentication import JwtAuthentication
from edx_rest_framework_extensions.auth.session.authentication import (
    SessionAuthenticationAllowInactiveUser,
)
from rest_framework import generics, permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from . import qr
from .models import IdentitySubmission
from .phone_countries import for_template as phone_countries
from .permissions import is_reviewer
from .rules import check_age, check_cccd_binding
from .serializers import (
    QR_INVALID, QR_UNREADABLE, SubmissionCreateSerializer, SubmissionStatusSerializer,
    clean_image, read_cccd_from_file,
)
from .ui import site_context
from .utils import vn_date

log = logging.getLogger(__name__)

AUTH_CLASSES = [JwtAuthentication, SessionAuthenticationAllowInactiveUser]
RENDERERS = [JSONRenderer]   # khong co trang test cua Django


def _is_verified(user):
    from lms.djangoapps.verify_student.services import IDVerificationService
    return IDVerificationService.user_is_verified(user)


def _course_list(user):
    from common.djangoapps.student.models import CourseEnrollment
    from lms.djangoapps.certificates.api import get_certificate_url
    from lms.djangoapps.certificates.models import GeneratedCertificate
    from lms.djangoapps.grades.api import CourseGradeFactory

    items = []
    for enrollment in CourseEnrollment.enrollments_for_user(user):
        key = enrollment.course_id
        item = {
            "course_id": str(key), "course_name": str(key), "mode": enrollment.mode,
            "passed": False, "percent": 0, "certificate_status": None, "certificate_url": None,
        }
        try:
            item["course_name"] = enrollment.course_overview.display_name
        except Exception:  # pylint: disable=broad-except
            pass
        try:
            grade = CourseGradeFactory().read(user, course_key=key)
            item["passed"] = bool(grade.passed)
            item["percent"] = round((grade.percent or 0) * 100)
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC IDV: khong doc duoc diem %s", key)
        cert = GeneratedCertificate.certificate_for_student(user, key)
        if cert:
            item["certificate_status"] = cert.status
            if cert.status == "downloadable":
                try:
                    item["certificate_url"] = get_certificate_url(
                        user_id=user.id, course_id=key, uuid=cert.verify_uuid)
                except Exception:  # pylint: disable=broad-except
                    pass
        items.append(item)
    return items


class StatusView(APIView):
    """GET: trang thai xac minh + ho so moi nhat + danh sach khoa hoc."""
    authentication_classes = AUTH_CLASSES
    permission_classes = [permissions.IsAuthenticated]
    renderer_classes = RENDERERS

    def get(self, request):
        user = request.user
        latest = IdentitySubmission.objects.filter(user=user).first()
        return Response({
            "username": user.username,
            "verified": _is_verified(user),
            "submission": SubmissionStatusSerializer(latest).data if latest else None,
            "courses": _course_list(user),
        })


class ScanQrView(APIView):
    """POST multipart (image): doc ma QR tren mat truoc CCCD, tra ve thong tin de dien san vao form."""
    authentication_classes = AUTH_CLASSES
    permission_classes = [permissions.IsAuthenticated]
    renderer_classes = RENDERERS
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        upload = request.FILES.get("image")
        if not upload:
            return Response({"detail": "Chưa có ảnh mặt trước CCCD."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            image = clean_image(upload, shrink=False)
        except ValidationError as exc:
            return Response({"detail": " ".join(str(m) for m in exc.detail)},
                            status=status.HTTP_400_BAD_REQUEST)

        data = read_cccd_from_file(image)
        if not data:
            return Response({"detail": QR_UNREADABLE, "code": "unreadable"},
                            status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        info = qr.parse_cccd(data)
        if not info:
            return Response({"detail": QR_INVALID, "code": "invalid"},
                            status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        msg = check_age(info["date_of_birth"]) or check_cccd_binding(request.user, info["id_number"])
        if msg:
            return Response({"detail": msg, "code": "rule"}, status=status.HTTP_409_CONFLICT)

        return Response({
            "id_number": info["id_number"],
            "full_name": info["full_name"],
            "date_of_birth": info["date_of_birth"].isoformat(),     # gui len lai khi nop
            "date_of_birth_display": vn_date(info["date_of_birth"]),
            "gender": info["gender"],
        })


class SubmitView(generics.CreateAPIView):
    """POST multipart: gui ho so CCCD."""
    authentication_classes = AUTH_CLASSES
    permission_classes = [permissions.IsAuthenticated]
    renderer_classes = RENDERERS
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = SubmissionCreateSerializer

    def create(self, request, *args, **kwargs):
        user = request.user
        if _is_verified(user):
            return Response({"detail": "Tài khoản đã được xác minh danh tính."},
                            status=status.HTTP_400_BAD_REQUEST)
        if IdentitySubmission.objects.filter(
            user=user, status=IdentitySubmission.STATUS_PENDING
        ).exists():
            return Response({"detail": "Hồ sơ của bạn đang chờ duyệt."},
                            status=status.HTTP_400_BAD_REQUEST)

        # Gioi han so lan gui trong 24 gio
        limit = settings.CUSC_IDV_MAX_SUBMISSIONS_PER_DAY
        since = timezone.now() - timedelta(hours=24)
        if IdentitySubmission.objects.filter(user=user, created_at__gte=since).count() >= limit:
            return Response(
                {"detail": f"Bạn đã gửi {limit} lần trong 24 giờ qua. Vui lòng thử lại sau."},
                status=status.HTTP_429_TOO_MANY_REQUESTS)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        submission = serializer.save(user=user)
        return Response(dict(SubmissionStatusSerializer(submission).data),
                        status=status.HTTP_201_CREATED)


ALLOWED_FIELDS = {"id_front", "id_back", "portrait"}


@login_required
def image_view(request, pk, field):
    """Anh CCCD: chi nguoi duyet (Quan tri he thong, Giao vu) va CHINH hoc vien cua ho so xem duoc."""
    if field not in ALLOWED_FIELDS:
        raise Http404
    submission = IdentitySubmission.objects.filter(pk=pk).first()
    reviewer = is_reviewer(request.user)
    if submission is None or not (reviewer or submission.user_id == request.user.id):
        if reviewer:
            raise Http404
        return HttpResponseForbidden("Bạn không có quyền xem ảnh CCCD.")   # khong tiet lo ho so co ton tai
    file_field = getattr(submission, field)
    if not file_field:
        raise Http404
    content_type = mimetypes.guess_type(file_field.name)[0] or "application/octet-stream"
    resp = FileResponse(file_field.open("rb"), content_type=content_type)
    resp["Cache-Control"] = "no-store, private, max-age=0"   # may dung chung: khong luu anh lai
    resp["X-Content-Type-Options"] = "nosniff"
    return resp


@login_required
def verify_page(request):
    """Trang xac thuc danh tinh cho hoc vien."""
    ctx = site_context(request)
    ctx.update({
        "username": request.user.username,
        "require_qr": settings.CUSC_IDV_REQUIRE_QR,
        "phone_countries": phone_countries(),
    })
    return render(request, "cusc_idv/verify.html", ctx)
