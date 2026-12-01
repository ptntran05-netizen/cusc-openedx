"""Khoa ho ten sau khi xac minh: ho ten in tren chung chi luon la ho ten tren CCCD."""
import logging

from django.db.models.signals import pre_save

log = logging.getLogger(__name__)


def lock_verified_name(sender, instance, **kwargs):  # pylint: disable=unused-argument
    if not instance.pk:
        return
    from .models import IdentitySubmission  # pylint: disable=import-outside-toplevel
    approved = (IdentitySubmission.objects
                .filter(user_id=instance.user_id, status=IdentitySubmission.STATUS_APPROVED)
                .order_by("-reviewed_at")
                .first())
    if approved and instance.name != approved.full_name:
        log.info("CUSC IDV: giu nguyen ho ten da xac minh cho user %s (bo qua '%s')",
                 instance.user_id, instance.name)
        instance.name = approved.full_name


def connect():
    try:
        from common.djangoapps.student.models import UserProfile  # pylint: disable=import-outside-toplevel
    except ImportError:
        return
    pre_save.connect(lock_verified_name, sender=UserProfile, dispatch_uid="cusc_idv_lock_verified_name")

    # 0.6.0: chuc mung khi nhan chung chi (email 1 lan)
    try:
        from openedx.core.djangoapps.signals.signals import COURSE_CERT_AWARDED  # pylint: disable=import-outside-toplevel
        from .congrats import on_cert_awarded  # pylint: disable=import-outside-toplevel
        COURSE_CERT_AWARDED.connect(on_cert_awarded, dispatch_uid="cusc_idv_congrats_email")
    except ImportError:
        log.warning("CUSC IDV: khong tim thay COURSE_CERT_AWARDED, tat email chuc mung")
