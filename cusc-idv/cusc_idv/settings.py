def plugin_settings(settings):
    """Gia tri mac dinh. Co the ghi de trong plugin Tutor cusc_idv.yml."""
    settings.CUSC_IDV_PRIVATE_ROOT = getattr(settings, "CUSC_IDV_PRIVATE_ROOT", "/openedx/data/cusc_idv_private")
    settings.CUSC_IDV_MAX_UPLOAD_MB = getattr(settings, "CUSC_IDV_MAX_UPLOAD_MB", 5)
    settings.CUSC_IDV_MAX_SUBMISSIONS_PER_DAY = getattr(settings, "CUSC_IDV_MAX_SUBMISSIONS_PER_DAY", 3)
    settings.CUSC_IDV_REQUIRE_QR = getattr(settings, "CUSC_IDV_REQUIRE_QR", True)
    settings.CUSC_IDV_MIN_AGE = getattr(settings, "CUSC_IDV_MIN_AGE", 16)
    settings.CUSC_IDV_REVIEWER_GROUP = getattr(settings, "CUSC_IDV_REVIEWER_GROUP", "Giáo vụ")
    # 0.6.0
    # Xac thuc 1 lan dung cho moi khoa hoc ve sau (mac dinh 36500 ngay ~ 100 nam; Open edX mac dinh chi 365 ngay)
    settings.CUSC_IDV_VALID_DAYS = getattr(settings, "CUSC_IDV_VALID_DAYS", 36500)
    # Anh luu tren server duoc thu nho canh dai nhat con 2000px (moi anh thuong 0,2-0,8 MB)
    settings.CUSC_IDV_STORE_MAX_SIDE = getattr(settings, "CUSC_IDV_STORE_MAX_SIDE", 2000)
    # Gui email chuc mung khi hoc vien nhan chung chi
    settings.CUSC_IDV_CONGRATS_EMAIL = getattr(settings, "CUSC_IDV_CONGRATS_EMAIL", True)
    settings.CUSC_IDV_ORG_NAME = getattr(settings, "CUSC_IDV_ORG_NAME",
                                         "Trung tâm Công nghệ Phần mềm Đại học Cần Thơ (CUSC)")
