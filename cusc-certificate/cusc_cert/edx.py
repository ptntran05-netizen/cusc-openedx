"""Lay model cua Open edX (import muon de plugin nap duoc khi chua co Open edX)."""


def certificate_template_model():
    from lms.djangoapps.certificates.models import CertificateTemplate  # pylint: disable=import-outside-toplevel
    return CertificateTemplate


def certificate_asset_model():
    from lms.djangoapps.certificates.models import CertificateTemplateAsset  # pylint: disable=import-outside-toplevel
    return CertificateTemplateAsset


def generated_certificate_model():
    from lms.djangoapps.certificates.models import GeneratedCertificate  # pylint: disable=import-outside-toplevel
    return GeneratedCertificate


def site_configuration_model():
    from openedx.core.djangoapps.site_configuration.models import SiteConfiguration  # pylint: disable=import-outside-toplevel
    return SiteConfiguration
