from django.db import models, transaction


class MauPhoi(models.Model):
    """Mot mau phoi (vd v3, v4). Vi tri va anh nam trong cac phien ban."""

    ma = models.SlugField("Mã phôi", max_length=50, unique=True, help_text="Ví dụ: v3, v4, khoa-ai-2026")
    ten = models.CharField("Tên", max_length=200)
    la_mac_dinh = models.BooleanField(
        "Phôi mặc định", default=False,
        help_text="Dùng cho template chưa gán phôi riêng. Chỉ một phôi là mặc định.",
    )
    phien_ban_hien_tai = models.ForeignKey(
        "PhienBanPhoi", verbose_name="Phiên bản hiện tại", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+",
    )
    tao_luc = models.DateTimeField("Tạo lúc", auto_now_add=True)

    class Meta:
        verbose_name = "Mẫu phôi"
        verbose_name_plural = "Mẫu phôi"
        ordering = ["ma"]

    def __str__(self):
        return "%s (%s)" % (self.ten, self.ma)

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.la_mac_dinh:
                MauPhoi.objects.exclude(pk=self.pk).filter(la_mac_dinh=True).update(la_mac_dinh=False)
            super().save(*args, **kwargs)


class PhienBanPhoi(models.Model):
    """Anh + vi tri cua mot mau phoi tai mot thoi diem. Khong sua, chi tao phien ban moi."""

    mau = models.ForeignKey(MauPhoi, verbose_name="Mẫu phôi", on_delete=models.PROTECT, related_name="phien_ban")
    so = models.PositiveIntegerField("Phiên bản số")
    anh_slug = models.SlugField(
        "Slug ảnh phôi", max_length=255,
        help_text="Asset slug trong Certificate template assets (vd cusc-phoi-v4).",
    )
    vi_tri = models.JSONField("Vị trí các ô", default=dict, blank=True)
    tao_luc = models.DateTimeField("Tạo lúc", auto_now_add=True)
    tao_boi = models.CharField("Tạo bởi", max_length=150, blank=True, default="")
    ghi_chu = models.CharField("Ghi chú", max_length=255, blank=True, default="")

    class Meta:
        verbose_name = "Phiên bản phôi"
        verbose_name_plural = "Phiên bản phôi"
        unique_together = [("mau", "so")]
        ordering = ["mau", "-so"]

    def __str__(self):
        return "%s – phiên bản %s" % (self.mau.ma, self.so)


class PhoiTheoTemplate(models.Model):
    """Gan mau phoi cho mot CertificateTemplate cua Open edX (chon theo to chuc, khoa, mode, ngon ngu)."""

    certificate_template_id = models.PositiveIntegerField(
        "Certificate template (id)", unique=True,
        help_text="Template trong Django Admin › Certificates › Certificate templates.",
    )
    mau = models.ForeignKey(MauPhoi, verbose_name="Mẫu phôi", on_delete=models.PROTECT, related_name="gan_template")

    class Meta:
        verbose_name = "Phôi theo template"
        verbose_name_plural = "Phôi theo template"

    def __str__(self):
        return "Template %s → %s" % (self.certificate_template_id, self.mau.ma)


class PhoiChungChi(models.Model):
    """Phien ban phoi da dung cho mot chung chi da cap. Doi phoi sau nay khong anh huong chung chi nay."""

    verify_uuid = models.CharField("Mã xác thực chứng chỉ", max_length=32, unique=True)
    phien_ban = models.ForeignKey(
        PhienBanPhoi, verbose_name="Phiên bản phôi", on_delete=models.PROTECT, related_name="chung_chi",
    )
    gan_luc = models.DateTimeField("Gắn lúc", auto_now_add=True)

    class Meta:
        verbose_name = "Phôi của chứng chỉ đã cấp"
        verbose_name_plural = "Phôi của chứng chỉ đã cấp"

    def __str__(self):
        return "%s → %s" % (self.verify_uuid, self.phien_ban)
