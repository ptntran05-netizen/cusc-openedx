import json

from django import forms
from django.contrib import admin, messages
from django.utils.html import format_html

from . import edx, services
from .models import MauPhoi, PhienBanPhoi, PhoiChungChi, PhoiTheoTemplate


def _slug_trong(goc):
    """Slug asset chua dung: goc, goc-2, goc-3..."""
    Asset = edx.certificate_asset_model()
    slug, i = goc, 1
    while Asset.objects.filter(asset_slug=slug).exists():
        i += 1
        slug = "%s-%s" % (goc, i)
    return slug


def _vi_tri_khoi_dau(mau):
    """Phoi moi bat dau tu vi tri cua chinh no, hoac cua phoi mac dinh, de keo chinh tiep."""
    for m in (mau, MauPhoi.objects.filter(la_mac_dinh=True).exclude(pk=mau.pk).first()):
        if m is not None and m.phien_ban_hien_tai_id:
            return dict(PhienBanPhoi.objects.get(pk=m.phien_ban_hien_tai_id).vi_tri or {})
    return {}


class MauPhoiForm(forms.ModelForm):
    anh_phoi = forms.FileField(
        label="Tải ảnh phôi mới", required=False,
        help_text="JPG/PNG phôi trống, A4 ngang. Tải ảnh mới sẽ tạo phiên bản mới; chứng chỉ đã cấp giữ phôi cũ.",
    )
    anh_slug_co_san = forms.ChoiceField(
        label="Hoặc dùng ảnh đã có", required=False,
        help_text="Asset slug đã có trong Certificate template assets.",
    )

    class Meta:
        model = MauPhoi
        fields = ["ma", "ten", "la_mac_dinh"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        try:
            slugs = list(edx.certificate_asset_model().objects.exclude(asset_slug=None).values_list("asset_slug", flat=True))
        except Exception:  # pylint: disable=broad-except
            slugs = []
        self.fields["anh_slug_co_san"].choices = [("", "— không chọn —")] + [(s, s) for s in slugs]

    def clean(self):
        data = super().clean()
        if data.get("anh_phoi") and data.get("anh_slug_co_san"):
            raise forms.ValidationError("Chỉ chọn một: tải ảnh mới hoặc dùng ảnh đã có.")
        if self.instance.pk is None and not (data.get("anh_phoi") or data.get("anh_slug_co_san")):
            raise forms.ValidationError("Phôi mới cần ảnh: tải ảnh phôi hoặc chọn ảnh đã có.")
        return data


class PhienBanInline(admin.TabularInline):
    model = PhienBanPhoi
    fk_name = "mau"
    extra = 0
    can_delete = False
    fields = ["so", "anh_slug", "tao_luc", "tao_boi", "ghi_chu", "so_chung_chi"]
    readonly_fields = fields
    ordering = ["-so"]

    def has_add_permission(self, request, obj=None):
        return False

    @admin.display(description="Số chứng chỉ đã cấp")
    def so_chung_chi(self, obj):
        return obj.chung_chi.count()


@admin.register(MauPhoi)
class MauPhoiAdmin(admin.ModelAdmin):
    form = MauPhoiForm
    list_display = ["ma", "ten", "la_mac_dinh", "phien_ban", "anh"]
    readonly_fields = ["phien_ban", "anh", "vi_tri_hien_tai"]
    fieldsets = [
        (None, {"fields": ["ma", "ten", "la_mac_dinh"]}),
        ("Ảnh phôi", {"fields": ["anh", "anh_phoi", "anh_slug_co_san"]}),
        ("Phiên bản hiện tại", {"fields": ["phien_ban", "vi_tri_hien_tai"]}),
    ]
    inlines = [PhienBanInline]

    @admin.display(description="Phiên bản")
    def phien_ban(self, obj):
        return obj.phien_ban_hien_tai.so if obj.phien_ban_hien_tai_id else "—"

    @admin.display(description="Ảnh (slug)")
    def anh(self, obj):
        return obj.phien_ban_hien_tai.anh_slug if obj.phien_ban_hien_tai_id else "—"

    @admin.display(description="Vị trí các ô (kéo chỉnh bằng ?chinh=1 trên chứng chỉ)")
    def vi_tri_hien_tai(self, obj):
        if not obj.phien_ban_hien_tai_id:
            return "—"
        return format_html("<pre style='white-space:pre-wrap'>{}</pre>",
                           json.dumps(obj.phien_ban_hien_tai.vi_tri, ensure_ascii=False, indent=1))

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        tep = form.cleaned_data.get("anh_phoi")
        slug = form.cleaned_data.get("anh_slug_co_san")
        if tep:
            Asset = edx.certificate_asset_model()
            slug = _slug_trong("cusc-phoi-%s" % obj.ma)
            # Khong dung objects.create(): CertificateTemplateAsset.save() tu luu 2 lan,
            # create() ep force_insert cho ca 2 lan -> trung khoa chinh.
            anh = Asset(description="CUSC phoi %s" % obj.ma, asset_slug=slug)
            anh.asset = tep
            anh.save()
        if slug:
            pb = services.tao_phien_ban(obj, slug, _vi_tri_khoi_dau(obj), nguoi=request.user.get_username(),
                                        ghi_chu="Ảnh phôi: %s" % slug)
            messages.info(request, "Đã tạo phiên bản %s với ảnh %s. Mở chứng chỉ thêm ?chinh=1 để kéo vị trí rồi bấm Lưu."
                          % (pb.so, slug))


@admin.register(PhienBanPhoi)
class PhienBanPhoiAdmin(admin.ModelAdmin):
    list_display = ["mau", "so", "anh_slug", "tao_luc", "tao_boi", "ghi_chu"]
    list_filter = ["mau"]
    readonly_fields = ["mau", "so", "anh_slug", "vi_tri", "tao_luc", "tao_boi", "ghi_chu"]
    actions = ["dung_lai"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(description="Dùng lại phiên bản này (tạo phiên bản mới giống hệt)")
    def dung_lai(self, request, queryset):
        for pb in queryset:
            moi = services.tao_phien_ban(pb.mau, pb.anh_slug, pb.vi_tri, nguoi=request.user.get_username(),
                                         ghi_chu="Dùng lại phiên bản %s" % pb.so)
            messages.info(request, "%s: đã tạo phiên bản %s từ phiên bản %s." % (pb.mau.ma, moi.so, pb.so))


class PhoiTheoTemplateForm(forms.ModelForm):
    certificate_template_id = forms.TypedChoiceField(label="Certificate template", coerce=int)

    class Meta:
        model = PhoiTheoTemplate
        fields = ["certificate_template_id", "mau"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        lua_chon = []
        try:
            for t in edx.certificate_template_model().objects.all().order_by("id"):
                pham_vi = ", ".join(x for x in [
                    "tổ chức %s" % t.organization_id if t.organization_id else "",
                    str(t.course_key) if t.course_key else "",
                    "mode %s" % t.mode if t.mode else "",
                    "ngôn ngữ %s" % t.language if t.language else "",
                ] if x)
                lua_chon.append((t.id, "%s – %s%s%s" % (t.id, t.name, " (%s)" % pham_vi if pham_vi else "",
                                                         "" if t.is_active else " [tắt]")))
        except Exception:  # pylint: disable=broad-except
            pass
        self.fields["certificate_template_id"].choices = lua_chon


@admin.register(PhoiTheoTemplate)
class PhoiTheoTemplateAdmin(admin.ModelAdmin):
    form = PhoiTheoTemplateForm
    list_display = ["certificate_template_id", "ten_template", "mau"]

    @admin.display(description="Template")
    def ten_template(self, obj):
        try:
            return edx.certificate_template_model().objects.get(pk=obj.certificate_template_id).name
        except Exception:  # pylint: disable=broad-except
            return "?"


@admin.register(PhoiChungChi)
class PhoiChungChiAdmin(admin.ModelAdmin):
    list_display = ["verify_uuid", "phien_ban", "gan_luc"]
    search_fields = ["verify_uuid"]
    list_filter = ["phien_ban__mau"]
    readonly_fields = ["verify_uuid", "phien_ban", "gan_luc"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
