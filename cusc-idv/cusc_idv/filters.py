import logging

from openedx_filters import PipelineStep
from openedx_filters.learning.filters import CertificateCreationRequested

log = logging.getLogger(__name__)


class RequireIdentityVerification(PipelineStep):
    """Chan cap chung chi (moi mode, ke ca honor) neu hoc vien chua xac minh CCCD."""

    def run_filter(self, user, course_key, mode, status, grade, generation_mode, **kwargs):  # pylint: disable=arguments-differ
        from lms.djangoapps.verify_student.services import IDVerificationService

        if not IDVerificationService.user_is_verified(user):
            log.info("CUSC IDV: chan cap chung chi %s cho %s - chua xac minh CCCD",
                     course_key, user.username)
            raise CertificateCreationRequested.PreventCertificateCreation(
                "Học viên chưa xác minh danh tính (CCCD)."
            )

        return {
            "user": user, "course_key": course_key, "mode": mode,
            "status": status, "grade": grade, "generation_mode": generation_mode,
        }
