import logging
import os
import re
import uuid

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.utils import timezone

from .utils import VN_TZ

log = logging.getLogger(__name__)

# (truong anh, ten loai anh trong ten file)
LOAI_ANH = (("id_front", "mat-truoc"), ("id_back", "mat-sau"), ("portrait", "chan-dung"))


def private_storage():
    return FileSystemStorage(location=settings.CUSC_IDV_PRIVATE_ROOT, base_url=None)


def upload_path(instance, filename):
    """Cach dat ten cu (0.5.0) - giu lai vi migration 0001 con tham chieu."""
    ext = os.path.splitext(filename)[1].lower() or ".jpg"
    return f"user_{instance.user_id}/{uuid.uuid4().hex}{ext}"


def user_folder(user_id, username):
    """Thu muc anh cua 1 hoc vien: u000012_hvien00331_3 (ma so tai khoan + ten dang nhap)."""
    safe = re.sub(r"[^A-Za-z0-9_.-]", "-", username or "")[:30] or "user"
    return f"u{int(user_id):06d}_{safe}"


def _named_path(instance, filename, kind):
    """Ten TAM luc tai len (chua co ma ho so): u000012_hvien00331_3/HS20261114-211830_mat-truoc_3f9a1c2b.jpg

    Ngay sau khi luu ho so, anh duoc doi ten theo ma ho so: u000012_hvien00331_3/HS-000016_mat-truoc.jpg
    (xem IdentitySubmission.doi_ten_anh). Ten file khong chua so CCCD (bao ve du lieu ca nhan).
    """
    ext = os.path.splitext(filename)[1].lower() or ".jpg"
    code = getattr(instance, "_cusc_ma_lan_gui", None)
    if not code:
        code = "HS" + timezone.localtime(timezone.now(), VN_TZ).strftime("%Y%m%d-%H%M%S")
        instance._cusc_ma_lan_gui = code  # pylint: disable=protected-access
    username = getattr(getattr(instance, "user", None), "username", "")
    return f"{user_folder(instance.user_id, username)}/{code}_{kind}_{uuid.uuid4().hex[:8]}{ext}"


def upload_front(instance, filename):
    return _named_path(instance, filename, "mat-truoc")


def upload_back(instance, filename):
    return _named_path(instance, filename, "mat-sau")


def upload_portrait(instance, filename):
    return _named_path(instance, filename, "chan-dung")


class IdentitySubmission(models.Model):
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Chờ duyệt"),
        (STATUS_APPROVED, "Đã duyệt"),
        (STATUS_REJECTED, "Từ chối"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="cusc_idv_submissions", verbose_name="Học viên",
    )
    full_name = models.CharField("Họ tên trên CCCD", max_length=255)
    id_number = models.CharField("Số CCCD", max_length=12)
    date_of_birth = models.DateField("Ngày sinh")
    phone_number = models.CharField("Số điện thoại", max_length=16, blank=True)

    @property
    def phone_display(self):
        from .phone_countries import display
        return display(self.phone_number)
    id_front = models.FileField("CCCD mặt trước", upload_to=upload_front, storage=private_storage)
    id_back = models.FileField("CCCD mặt sau", upload_to=upload_back, storage=private_storage)
    portrait = models.FileField("Ảnh chân dung", upload_to=upload_portrait, storage=private_storage)

    status = models.CharField(
        "Trạng thái", max_length=20, choices=STATUS_CHOICES,
        default=STATUS_PENDING, db_index=True,
    )
    reject_reason = models.TextField("Lý do từ chối", blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+", verbose_name="Người duyệt",
    )
    reviewed_at = models.DateTimeField("Thời điểm duyệt", null=True, blank=True)
    created_at = models.DateTimeField("Ngày gửi", auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Hồ sơ CCCD"
        verbose_name_plural = "Hồ sơ CCCD"

    def masked_id(self):
        return "*" * 8 + self.id_number[-4:]

    @property
    def ma_ho_so(self):
        """Ma ho so hien thi: HS-000005."""
        return f"HS-{self.pk:06d}" if self.pk else ""

    @property
    def thu_muc_anh(self):
        """Thu muc chua anh cua ho so (tuong doi so voi CUSC_IDV_PRIVATE_ROOT)."""
        name = self.id_front.name if self.id_front else ""
        return name.rsplit("/", 1)[0] + "/" if "/" in name else ""

    def __str__(self):
        return f"#{self.pk} {self.user.username} - {self.get_status_display()}"

    def ten_anh_chuan(self, field, kind):
        """Ten file theo ma ho so: u000092_tngoc_005/HS-000016_mat-truoc.jpg"""
        current = getattr(self, field).name or ""
        ext = os.path.splitext(current)[1].lower() or ".jpg"
        return f"{user_folder(self.user_id, self.user.username)}/{self.ma_ho_so}_{kind}{ext}"

    def doi_ten_anh(self, thu=False):
        """Doi ten 3 anh cho trung voi ma ho so. Tra ve danh sach (ten cu, ten moi) da (hoac se) doi.

        Anh duoc luu truoc voi ten tam (chua co ma ho so luc tai len), ngay sau khi luu ho so
        se duoc doi ten. Chi doi ten tren cung o dia (os.rename), khong chep, khong xoa noi dung.
        """
        if not self.pk:
            return []
        changes, done = {}, []
        for field, kind in LOAI_ANH:
            f = getattr(self, field)
            if not f or not f.name:
                continue
            new = self.ten_anh_chuan(field, kind)
            if f.name == new:
                continue
            src, dst = f.storage.path(f.name), f.storage.path(new)
            if not os.path.exists(src) or os.path.exists(dst):
                log.warning("CUSC IDV: bo qua doi ten anh %s -> %s (khong co file cu hoac da co file moi)", f.name, new)
                continue
            done.append((f.name, new))
            if thu:
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.rename(src, dst)
            changes[field] = new
        if changes:
            type(self).objects.filter(pk=self.pk).update(**changes)
            for field, new in changes.items():
                getattr(self, field).name = new
        return done

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        try:
            self.doi_ten_anh()          # luc nay da co ma ho so (pk) -> dat ten anh theo ma ho so
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC IDV: khong doi ten duoc anh cua ho so %s", self.pk)


class CertificateCongrats(models.Model):
    """Da chuc mung hoc vien nhan chung chi chua (email + man hinh chuc mung lan dau)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="cusc_idv_congrats", verbose_name="Học viên")
    course_id = models.CharField("Khóa học", max_length=255)
    emailed_at = models.DateTimeField("Đã gửi email", null=True, blank=True)
    seen_at = models.DateTimeField("Đã xem lời chúc mừng", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Lời chúc mừng chứng chỉ"
        verbose_name_plural = "Lời chúc mừng chứng chỉ"
        constraints = [models.UniqueConstraint(fields=["user", "course_id"], name="cusc_idv_congrats_user_course")]

    def __str__(self):
        return f"{self.user_id} - {self.course_id}"
