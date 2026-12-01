from pathlib import Path
from tutor import hooks

ROOT = Path(__file__).parent / 'cusc_certificate_templates'
hooks.Filters.ENV_TEMPLATE_ROOTS.add_item(str(ROOT))
hooks.Filters.ENV_TEMPLATE_TARGETS.add_item(
    ('cusc_certificate', 'build/openedx')
)

hooks.Filters.ENV_PATCHES.add_item((
    'openedx-lms-common-settings',
    'FEATURES["CUSTOM_CERTIFICATE_TEMPLATES_ENABLED"] = True\n'
    'FEATURES["CERTIFICATES_HTML_VIEW"] = True\n'
    'FEATURES["CERTIFICATES_INSTRUCTOR_GENERATION"] = True'
))
hooks.Filters.ENV_PATCHES.add_item((
    'openedx-cms-common-settings',
    'FEATURES["CERTIFICATES_HTML_VIEW"] = True'
))
# Cai Django plugin cusc-certificate (phoi, vi tri, QR) vao image. Khong sua ma nguon edx-platform.
hooks.Filters.ENV_PATCHES.add_item((
    'openedx-dockerfile-post-python-requirements',
    'COPY --link cusc_certificate/cusc-certificate /tmp/cusc-certificate\n'
    'RUN --mount=type=cache,target=/openedx/.cache/pip,sharing=shared '
    '$PIP_COMMAND install /tmp/cusc-certificate'
))
