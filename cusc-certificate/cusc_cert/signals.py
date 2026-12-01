import logging

from django.db.models.signals import post_save

from . import services

log = logging.getLogger(__name__)


def ghim_khi_cap(sender, instance, **kwargs):  # pylint: disable=unused-argument
    """Chung chi chuyen sang downloadable: ghim phien ban phoi hien tai (giu phoi luc cap)."""
    try:
        if getattr(instance, "status", "") != "downloadable" or not getattr(instance, "verify_uuid", ""):
            return
        if services.phien_ban_da_ghim(instance.verify_uuid):
            return
        from lms.djangoapps.certificates.api import get_certificate_template  # pylint: disable=import-outside-toplevel
        template = get_certificate_template(instance.course_id, instance.mode, None)
        pb = services.phien_ban_hien_tai_cho_template(getattr(template, "id", None))
        services.ghim_chung_chi(instance.verify_uuid, pb)
    except Exception:  # pylint: disable=broad-except
        log.exception("CUSC layout: khong ghim duoc phoi cho chung chi %s", getattr(instance, "verify_uuid", ""))


def ket_noi():
    try:
        from lms.djangoapps.certificates.models import GeneratedCertificate  # pylint: disable=import-outside-toplevel
    except Exception:  # pylint: disable=broad-except
        log.warning("CUSC layout: khong tim thay GeneratedCertificate, bo qua signal")
        return
    post_save.connect(ghim_khi_cap, sender=GeneratedCertificate, dispatch_uid="cusc_cert_ghim_khi_cap")
