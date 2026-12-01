from django.apps import AppConfig


class CuscCertConfig(AppConfig):
    name = "cusc_cert"
    verbose_name = "CUSC - Chứng chỉ (phôi, vị trí, QR)"
    default_auto_field = "django.db.models.BigAutoField"

    # Filter dang ky o settings "production": lms/envs/common.py dinh nghia
    # OPEN_EDX_FILTERS_CONFIG SAU khi nap plugin "common", dang ky o "common" se bi ghi de.
    # tutor dev (devstack) cung nap settings production.
    plugin_app = {
        "url_config": {
            "lms.djangoapp": {
                "namespace": "cusc_cert",
                "regex": r"^api/cusc-cert/",
                "relative_path": "urls",
            }
        },
        "settings_config": {
            "lms.djangoapp": {
                "production": {"relative_path": "settings"},
            }
        },
    }

    def ready(self):
        from . import signals  # pylint: disable=import-outside-toplevel
        signals.ket_noi()
