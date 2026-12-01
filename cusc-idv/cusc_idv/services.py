import logging
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import IdentitySubmission
from .rules import CccdBindingError, ensure_can_approve  # noqa: F401

log = logging.getLogger(__name__)


def approve(submission, reviewer):
    from common.djangoapps.student.models import CourseEnrollment
    from lms.djangoapps.certificates.generation_handler import generate_certificate_task
    from lms.djangoapps.verify_student.models import ManualVerification

    ensure_can_approve(submission)   # 1 tai khoan - 1 CCCD, 1 CCCD - 1 tai khoan, du tuoi
    user = submission.user
    with transaction.atomic():
        submission.status = IdentitySubmission.STATUS_APPROVED
        submission.reviewed_by = reviewer
        submission.reviewed_at = timezone.now()
        submission.reject_reason = ""
        submission.save()

        # Danh dau "da xac minh" theo co che chinh thuc cua Open edX
        # Xac thuc 1 lan dung cho moi khoa ve sau (CUSC_IDV_VALID_DAYS, mac dinh ~100 nam)
        ManualVerification.objects.create(
            user=user,
            status="approved",
            name=submission.full_name,
            reason=f"CUSC IDV #{submission.pk} - CCCD {submission.masked_id()}",
            expiration_date=timezone.now() + timedelta(days=settings.CUSC_IDV_VALID_DAYS),
        )

        # Ho ten (doc tu QR tren the) se in len chung chi
        profile = user.profile
        profile.name = submission.full_name
        profile.save()

    # Thu cap chung chi cho cac khoa da dat (khoa chua dat se tu bo qua)
    for enrollment in CourseEnrollment.enrollments_for_user(user):
        try:
            generate_certificate_task(user, enrollment.course_id)
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC IDV: loi khi cap chung chi %s cho %s", enrollment.course_id, user.username)


def reject(submission, reviewer, reason):
    submission.status = IdentitySubmission.STATUS_REJECTED
    submission.reviewed_by = reviewer
    submission.reviewed_at = timezone.now()
    submission.reject_reason = reason
    submission.save()
