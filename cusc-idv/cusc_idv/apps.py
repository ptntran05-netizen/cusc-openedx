from django.apps import AppConfig


class CuscIdvConfig(AppConfig):
    name = "cusc_idv"
    verbose_name = "CUSC - Xác thực danh tính"
    default_auto_field = "django.db.models.BigAutoField"

    plugin_app = {
        "url_config": {
            "lms.djangoapp": {
                "namespace": "cusc_idv",
                "regex": r"^api/cusc-idv/",
                "relative_path": "urls",
            }
        },
        "settings_config": {
            "lms.djangoapp": {
                "common": {"relative_path": "settings"},
            }
        },
    }

    def ready(self):
        from . import signals  # noqa: F401  pylint: disable=import-outside-toplevel,unused-import
        signals.connect()
