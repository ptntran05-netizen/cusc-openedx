"""Thong tin dung chung de cac trang cusc-idv co cung dau trang (header) voi he thong (cac MFE).

Lay tu cau hinh Open edX (plugin Tutor mfe), khong ghi cung dia chi:
- Logo:          CUSC_IDV_LOGO_URL (neu khai) hoac MFE_CONFIG["LOGO_URL"] (cung logo voi header cac MFE)
- Ten he thong:  PLATFORM_NAME
- Trang chu:     LMS "/" (tu chuyen sang Catalog), Cac khoa hoc: LMS "/courses"
- Trang hoc vien, Ho so, Tai khoan: cac MFE tuong ung
"""
from django.conf import settings
from django.urls import reverse


def _url(name, default):
    value = getattr(settings, name, None) or default
    return str(value)


def site_context(request):
    lms = str(getattr(settings, "LMS_ROOT_URL", "") or "").rstrip("/")
    mfe_config = getattr(settings, "MFE_CONFIG", {}) or {}
    user = getattr(request, "user", None)
    username = user.username if user is not None and user.is_authenticated else ""

    profile = _url("PROFILE_MICROFRONTEND_URL", "")
    if profile:
        profile = profile.rstrip("/") + "/" + username if username else profile
    else:
        profile = f"{lms}/u/{username}"

    from .permissions import is_reviewer  # pylint: disable=import-outside-toplevel
    return {
        "site": {
            "name": getattr(settings, "PLATFORM_NAME", "Open edX"),
            "logo": (getattr(settings, "CUSC_IDV_LOGO_URL", "") or mfe_config.get("LOGO_URL")
                     or f"{lms}/theming/asset/images/logo.png"),
            "home": f"{lms}/",
            "courses": f"{lms}/courses",
            "dashboard": _url("LEARNER_HOME_MICROFRONTEND_URL", f"{lms}/dashboard"),
            "profile": profile,
            "account": _url("ACCOUNT_MICROFRONTEND_URL", f"{lms}/account/settings"),
            "verify": reverse("cusc_idv:verify_page"),
            "review": reverse("cusc_idv:review_list") if user is not None and is_reviewer(user) else "",
            "logout": f"{lms}/logout",
            "username": username,
        }
    }
