FILTER_RENDER = "org.openedx.learning.certificate.render.started.v1"
STEPS = [
    "cusc_cert.filters.AddCuscLayout",
    "cusc_cert.filters.AddCertificateQrCode",
]


def plugin_settings(settings):
    """Cong them cac buoc CUSC vao filter CertificateRenderStarted, khong ghi de cau hinh san co."""
    config = getattr(settings, "OPEN_EDX_FILTERS_CONFIG", None) or {}
    entry = config.setdefault(FILTER_RENDER, {})
    entry.setdefault("fail_silently", False)
    pipeline = list(entry.get("pipeline") or [])
    for step in STEPS:
        if step not in pipeline:
            pipeline.append(step)
    entry["pipeline"] = pipeline
    settings.OPEN_EDX_FILTERS_CONFIG = config
