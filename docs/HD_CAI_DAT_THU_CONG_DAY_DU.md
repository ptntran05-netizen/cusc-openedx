> **Bản làm tay đầy đủ** (dán từng file code). Cài bằng repo thì dùng [HUONG_DAN_CAI_DAT_MAY_AO.md](../HUONG_DAN_CAI_DAT_MAY_AO.md). Bản này tạo code ở `~/cusc-idv` (mount `/mnt/cusc-idv`) thay vì `~/cusc-openedx`; mã nguồn trong bản này giống hệt mã trong repo.

# HƯỚNG DẪN CÀI ĐẶT CHỨNG THỰC DANH TÍNH (CCCD) VÀ CHỨNG CHỈ CUSC

Tài liệu cài **đầy đủ, đúng như máy đang chạy**: plugin chứng chỉ `cusc-certificate` 2.1.0 với phôi CUSC 2026, plugin xác thực danh tính `cusc-idv` 0.6.3, trang xác minh chứng chỉ (Tải PNG/PDF, chia sẻ, thông tin xác minh), nút Cấp chứng chỉ, chương *Bắt đầu: Xác thực danh tính*, khóa test, trang chủ Catalog, email chúc mừng và cách test nhanh.

Tài liệu **thay thế** các tài liệu trước: `005_CUSC_Certificate_v1.4`, `005B_ChungChi_PhoiChung_CUSC_v5`, `005G_TrangXacMinh_ChungChi`, `CAP_NHAT_cusc-idv_0.6.x`, `HD_CAI_DAT_ChungChi_va_XacThucDanhTinh_CUSC`. Thư mục `3_DoiPhoi` (005F) chỉ dùng khi đổi phôi trên máy đang chạy bản cũ.

| Mục | Giá trị |
|---|---|
| Máy cài | Ubuntu 24.04 (VirtualBox), user `ubuntu`, Tutor **22.0.2**, chạy `tutor dev`, Open edX **Verawood** |
| Đã có sẵn | Open edX chạy được; giao diện CUSC (MFE trong `~/micro-frontend`, có `frontend-app-account` được mount); plugin Tutor `mfe` và `homepage` đang bật |
| Cài mới | ① Plugin chứng chỉ `cusc-certificate` 2.1.0 (Phần 1) ② Phôi CUSC 2026, template có trang xác minh, tên hệ thống *CUSC Academy* (Phần 2) ③ Plugin `cusc-idv` 0.6.3 (Phần 3–7) ④ Nút Cấp chứng chỉ, chương Bắt đầu, khóa test (Phần 8) ⑤ Trang chủ Catalog (Phần 9) |
| File đi kèm (bộ `BoCaiDat_ChungChi_CUSC`) | `2_PhoiChung/cusc_phoi_2026_en.jpg` (ảnh phôi), `2_PhoiChung/cusc_phoi_chung_plugin.html` (template), `2_PhoiChung/MauKetQua_ChungChi.png` và `4_TrangXacMinh/MauKetQua_TrangXacMinh.png` (ảnh mẫu để đối chiếu). Để trên **máy Windows**, dùng khi tải lên bằng trình duyệt. Template phải là **bản mới** (có trang xác minh): mở bằng Notepad tìm được chữ `xm-nut` |
| Thư viện ngoài | `qrcode` 8.2 (in QR lên chứng chỉ), `zxing-cpp` 3.1.1 (Apache 2.0, đọc QR trên CCCD), `flag-icons` 7.2.3 (MIT, ảnh cờ, tải qua CDN jsDelivr) |
| Số file code | Chứng chỉ: 18 file `.py` + `cusc_certificate.py`. Xác thực: 40 file + `cusc_idv.yml` |

## Luồng hoạt động sau khi cài xong

| # | Ai | Việc | Xử lý ở đâu |
|---|---|---|---|
| 1 | Học viên | Học xong, đạt điểm, bấm **🎓 Cấp chứng chỉ** (unit cuối khóa) | `cusc-idv` › `views_cert.py` |
| 2 | Hệ thống | Chưa xác thực CCCD → **chuyển sang trang xác thực**, không cấp chứng chỉ | `views_cert.py` → `/api/cusc-idv/xac-thuc/?khoa=...` |
| 3 | Học viên | Tải ảnh CCCD (đọc QR), nhập số điện thoại, chụp chân dung, gửi hồ sơ | `verify.html`, `views.py` |
| 4 | Giáo vụ / Admin | Mở trang duyệt, bấm **Duyệt** | `views_review.py` |
| 5 | Hệ thống | Duyệt xong **tự cấp chứng chỉ** cho các khóa đã đạt; họ tên in là họ tên trên CCCD; **gửi email chúc mừng** | `services.approve()`, `congrats.py` |
| 6 | Học viên | Bấm lại nút → màn hình **🎉 Chúc mừng** (pháo giấy lần đầu) → **Xem chứng chỉ**: phôi CUSC 2026, QR xác thực | `cert_request.html`, `cusc-certificate` (filter render) |

- Mọi cách cấp chứng chỉ (nút, lệnh, Giáo vụ…) đều đi qua bộ chặn `cusc_idv.filters.RequireIdentityVerification`: **chưa xác thực thì không có chứng chỉ**, kể cả chế độ honor.
- **Xác thực 1 lần là đủ:** học viên đã được duyệt thì các khóa sau bấm nút là nhận chứng chỉ ngay (xác thực có hiệu lực 100 năm, `CUSC_IDV_VALID_DAYS`). Học viên có thể **xác thực trước khi học** từ khung *Xác thực danh tính* trên trang Hồ sơ/Tài khoản hoặc menu tài khoản.
- Các trang Xác thực, Cấp chứng chỉ, Duyệt hồ sơ dùng **chung đầu trang với hệ thống** (logo, Trang chủ, Các khóa học, menu tài khoản).
- Tài khoản **đã có chứng chỉ từ trước** bấm nút sẽ thấy ngay "Chứng chỉ của bạn đã được cấp" (không hỏi xác thực lại). Muốn test luồng phải dùng **tài khoản mới** (Phần 12).

## Quy ước

- Mỗi khung code là **một lần copy**: copy nguyên khung, dán vào terminal máy ảo (user `ubuntu`). Khung `text`/`json`/`html` là để dán vào trình duyệt.
- Mỗi bước có **Mục đích**, **lệnh** và **Kết quả đúng**. Kết quả khác thì dừng lại, tra **Phần 13**.
- Tài liệu **không ghi mật khẩu thật**. Lệnh `createuser` sẽ hỏi mật khẩu, bạn tự đặt (gõ không hiện chữ là bình thường).
- Tài khoản `giaovu1`, `hocvien03` là **tài khoản test**.
- **Trình duyệt:** cửa sổ thường chỉ đăng nhập **admin** (Studio, Django Admin, trang duyệt). Học viên dùng **cửa sổ ẩn danh** (Ctrl+Shift+N). Mở Studio bằng tài khoản học viên sẽ thấy *Under Construction*.
- Khóa học trong ví dụ là `course-v1:OpenedX+DemoX+DemoCourse`. Khóa khác thì đổi mã khóa trong lệnh.

## ⚠️ Các bước XÓA

- **Không có bước nào dùng `rm -rf`** hay xóa file/thư mục trên máy ảo.
- File bị sửa trong MFE Account được sao lưu `*.bak-cusc-idv` trước (Phần 7).
- Thao tác xóa duy nhất là trên giao diện, **chỉ khi bị trùng**: xóa khối *Certificate details* thừa trong Studio (Bước 2.2). Lệnh xóa cache ở Phần 9 chỉ xóa bộ nhớ đệm, không xóa dữ liệu.

## Thứ tự cài và lý do

1. **Chứng chỉ trước** (Phần 1–2): cần `tutor images build openedx-dev`, lệnh này **tạo lại container LMS**.
2. **Xác thực sau** (Phần 3–7): `cusc-idv` cài bằng `pip install -e` **bên trong container LMS**, nên phải cài sau khi build. Về sau mỗi lần build lại image thì làm **Phần 11** (cài lại 1 lệnh).
3. **Nút, trang chủ, test** (Phần 8–12).

Trước mỗi phần lớn nên chụp snapshot VirtualBox (tên gợi ý ghi ở cuối mỗi phần).

## Mục lục

- Phần 0. Kiểm tra máy trước khi cài (chỉ đọc)
- Phần 1. Plugin chứng chỉ `cusc-certificate` 2.1.0
- Phần 2. Phôi CUSC 2026, người ký, template (Studio + Django Admin)
- Phần 3. Tạo mã nguồn plugin xác thực `~/cusc-idv`
- Phần 4. Cài `cusc-idv` vào LMS
- Phần 5. Bật bắt buộc xác thực trước khi cấp chứng chỉ
- Phần 6. Tài khoản Giáo vụ
- Phần 7. Trang Tài khoản (MFE Account): chuyển trang xác minh cũ
- Phần 8. Khóa học: nút Cấp chứng chỉ, chương Bắt đầu, khóa test
- Phần 9. Trang chủ chuyển sang Catalog (cổng 1998)
- Phần 10. Cho phép camera trên trình duyệt
- Phần 11. Khi container LMS bị tạo lại (sau mỗi lần build)
- Phần 12. Kiểm thử: test nhanh và test toàn bộ luồng
- Phần 13. Lỗi thường gặp và cách sửa
- Phần 14. Sao lưu, chỉnh vị trí ô, đổi phôi
- Phụ lục. Đường dẫn, thư mục, dữ liệu

---

## Phần 0. Kiểm tra máy trước khi cài (chỉ đọc)

Phần này chỉ xem, không sửa gì.

### Bước 0.1. Phiên bản Tutor và các dịch vụ

**Mục đích:** Đúng Tutor 22.0.2 và Open edX đang chạy.

```bash
tutor --version && tutor dev status
```

**Kết quả đúng:** `tutor, version 22.0.2`; các dịch vụ `lms`, `cms`, `mysql`, `mongodb` đều `Up`.

### Bước 0.2. Plugin Tutor hiện có

**Mục đích:** Xác nhận `mfe`, `homepage` đang bật và **chưa** cài `cusc_certificate`, `cusc_idv`.

```bash
tutor plugins list
```

```bash
ls "$(tutor plugins printroot)"
```

**Kết quả đúng:** lệnh 1 có `mfe` và `homepage` ở trạng thái `enabled`, **không** có `cusc_certificate`, `cusc_idv`. Lệnh 2 **không** có `cusc_certificate.py`, `cusc_certificate_templates`, `cusc_idv.yml`. Nếu đã có thì máy này đã cài trước đó: dừng lại, chụp snapshot rồi mới cài đè.

### Bước 0.3. Chưa có thư mục `~/cusc-idv`

**Mục đích:** Tránh ghi đè code cũ.

```bash
ls ~/cusc-idv
```

**Kết quả đúng:** `No such file or directory`. Nếu đã có thì đổi tên thư mục cũ (`mv ~/cusc-idv ~/cusc-idv.cu`) rồi làm tiếp.

### Bước 0.4. MFE Account của giao diện CUSC

**Mục đích:** Phần 7 sẽ sửa 1 route trong MFE này.

```bash
ls ~/micro-frontend/frontend-app-account/src/index.jsx
```

```bash
tutor mounts list | grep frontend-app-account
```

**Kết quả đúng:** lệnh 1 in lại đúng đường dẫn file; lệnh 2 có dòng chứa `frontend-app-account`.

### Bước 0.5. Mạng và ổ đĩa

**Mục đích:** Build image (Phần 1) cần mạng và nhiều chỗ trống.

```bash
ping -c 2 1.1.1.1; df -h / | tail -1
```

**Kết quả đúng:** ping có `0% packet loss`; cột `Avail` còn **trên 15 GB**. Ổ Windows chứa máy ảo cũng phải còn **trên 20 GB**, nếu không VirtualBox tạm dừng máy (`VERR_DISK_FULL`).

**Snapshot:** tắt máy (`sudo shutdown -h now`), chụp `TruocCaiChungChi_IDV`, bật lại, `tutor dev start -d`.

---

## Phần 1. Plugin chứng chỉ `cusc-certificate` 2.1.0

Django plugin gắn vào filter chuẩn `org.openedx.learning.certificate.render.started.v1`, **không sửa mã nguồn edx-platform**. Plugin làm 4 việc: in **QR + link xác thực** lên chứng chỉ thật; lưu **phôi + vị trí các ô** theo **phiên bản**; chứng chỉ đã cấp **giữ phôi lúc cấp**; **chọn phôi theo Certificate template**.

Mỗi bước dưới tạo 1 file bằng `cat > ... << 'CUSC_EOF'`. Copy **cả khung** (từ dòng `D=...` tới dòng `CUSC_EOF`). Đúng thì **không in gì**. Terminal có thể hiện chữ chồng nhau khi dán khung dài: không sao, bước kiểm tra md5 ở cuối phần sẽ xác nhận.

### Bước 1.1. Tạo thư mục và các file `__init__.py`

**Mục đích:** Cấu trúc thư mục của gói `cusc-certificate` (nằm trong thư mục plugin Tutor để được COPY vào image).

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
mkdir -p "$D/cusc_cert/management/commands" "$D/cusc_cert/migrations"
: > "$D/cusc_cert/__init__.py"; : > "$D/cusc_cert/management/__init__.py"; : > "$D/cusc_cert/management/commands/__init__.py"; : > "$D/cusc_cert/migrations/__init__.py"
ls -R "$D"
```

**Kết quả đúng:** in ra cây thư mục có `cusc_cert`, `management/commands`, `migrations` và 4 file `__init__.py`.

### Bước 1.2. Tạo file `setup.py`

**Mục đích:** Khai báo gói `cusc-certificate` 2.1.0, cài kèm `qrcode==8.2`, đăng ký plugin LMS `cusc_cert`.

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/setup.py" << 'CUSC_EOF'
from setuptools import find_packages, setup

setup(
    name="cusc-certificate",
    version="2.1.0",
    description="CUSC - Chung chi: QR xac thuc, phoi va vi tri (Open edX Filter)",
    packages=find_packages(),
    include_package_data=True,
    install_requires=["qrcode==8.2"],  # Pillow da co san trong Open edX
    entry_points={
        "lms.djangoapp": ["cusc_cert = cusc_cert.apps:CuscCertConfig"],
    },
)
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.3. Tạo file `cusc_cert/apps.py`

**Mục đích:** Đăng ký app với LMS: đường dẫn `/api/cusc-cert/`, cấu hình, tín hiệu giữ phôi.

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/apps.py" << 'CUSC_EOF'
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
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.4. Tạo file `cusc_cert/settings.py`

**Mục đích:** **Cộng thêm** 2 bước `AddCuscLayout`, `AddCertificateQrCode` vào filter render (không ghi đè filter của plugin khác).

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/settings.py" << 'CUSC_EOF'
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
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.5. Tạo file `cusc_cert/vi_tri.py`

**Mục đích:** Kiểm tra dữ liệu vị trí, cỡ chữ, kiểu chữ các ô trên phôi.

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/vi_tri.py" << 'CUSC_EOF'
"""Kiem tra JSON vi tri cac o tren phoi (don vi: % cua phoi A4 ngang)."""

O_CHU = ("ho_va_ten", "ten_khoa_hoc", "don_vi", "thoi_luong", "ngay_cap", "ngay_cap_en", "ma_so", "chuc_vu", "nguoi_ky")
TRUONG = {k: ("x", "y", "co_chu", "canh") for k in O_CHU}
# Kieu chu (khong bat buoc) cho o chu: mau "#rrggbb", font cond/sans/serif, dam, in_hoa
FONT = ("cond", "sans", "serif")
TRUONG.update({"chu_ky": ("x", "y", "rong", "cao"), "logo": ("x", "y", "rong", "cao"), "qr": ("x", "y", "rong")})
GIOI_HAN = {"x": (-20.0, 120.0), "y": (-20.0, 120.0), "co_chu": (0.2, 20.0), "rong": (0.5, 100.0), "cao": (0.5, 100.0)}


class ViTriKhongHopLe(ValueError):
    pass


def lam_sach(vi_tri, day_du=True):
    """
    Tra ve dict vi tri hop le. O = None nghia la tat o do. Sai thi bao ViTriKhongHopLe.
    day_du=False (chuyen du lieu cu): bo qua o la va truong thieu/sai thay vi bao loi.
    """
    if not isinstance(vi_tri, dict):
        raise ViTriKhongHopLe("vi_tri phai la mot doi tuong JSON")
    kq = {}
    for o, gia_tri in vi_tri.items():
        if o not in TRUONG:
            if not day_du:
                continue
            raise ViTriKhongHopLe("O khong ton tai: %s" % o)
        if gia_tri is None:
            kq[o] = None
            continue
        if not isinstance(gia_tri, dict):
            if not day_du:
                continue
            raise ViTriKhongHopLe("O %s phai la doi tuong hoac null" % o)
        sach = {}
        for truong in TRUONG[o]:
            try:
                if truong not in gia_tri:
                    raise ViTriKhongHopLe("O %s thieu %s" % (o, truong))
                v = gia_tri[truong]
                if truong == "canh":
                    if v not in ("giua", "trai"):
                        raise ViTriKhongHopLe("O %s: canh phai la giua hoac trai" % o)
                    sach[truong] = v
                    continue
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    raise ViTriKhongHopLe("O %s: %s phai la so" % (o, truong))
                thap, cao = GIOI_HAN[truong]
                if not thap <= float(v) <= cao:
                    raise ViTriKhongHopLe("O %s: %s ngoai khoang %s..%s" % (o, truong, thap, cao))
                sach[truong] = round(float(v), 2)
            except ViTriKhongHopLe:
                if day_du:
                    raise
        if o in O_CHU:
            for truong, v in gia_tri.items():
                if truong in TRUONG[o]:
                    continue
                try:
                    sach[truong] = _kieu(o, truong, v)
                except ViTriKhongHopLe:
                    if day_du:
                        raise
        elif day_du:
            la = [t for t in gia_tri if t not in TRUONG[o]]
            if la:
                raise ViTriKhongHopLe("O %s khong co truong %s" % (o, la[0]))
        if sach:
            kq[o] = sach
    return kq


def _kieu(o, truong, v):
    """Kiem tra mot truong kieu chu tuy chon cua o chu."""
    if truong == "mau":
        if isinstance(v, str) and len(v) == 7 and v[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in v[1:]):
            return v.lower()
        raise ViTriKhongHopLe("O %s: mau phai dang #rrggbb" % o)
    if truong == "font":
        if v in FONT:
            return v
        raise ViTriKhongHopLe("O %s: font phai la %s" % (o, "/".join(FONT)))
    if truong in ("dam", "in_hoa"):
        if isinstance(v, bool):
            return v
        raise ViTriKhongHopLe("O %s: %s phai la true/false" % (o, truong))
    raise ViTriKhongHopLe("O %s khong co truong %s" % (o, truong))
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.6. Tạo file `cusc_cert/edx.py`

**Mục đích:** Lấy model chứng chỉ của Open edX (import muộn).

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/edx.py" << 'CUSC_EOF'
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
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.7. Tạo file `cusc_cert/models.py`

**Mục đích:** 4 bảng: Mẫu phôi, Phiên bản phôi, Phôi theo template, Phôi của chứng chỉ đã cấp.

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/models.py" << 'CUSC_EOF'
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
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.8. Tạo file `cusc_cert/services.py`

**Mục đích:** Chọn phôi cho template, tạo phiên bản mới, giữ phôi khi cấp.

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/services.py" << 'CUSC_EOF'
import logging

from django.db import IntegrityError, transaction
from django.db.models import Max

from .models import MauPhoi, PhienBanPhoi, PhoiChungChi, PhoiTheoTemplate

log = logging.getLogger(__name__)


def mau_cho_template(template_id):
    """Mau phoi gan cho CertificateTemplate; chua gan thi dung phoi mac dinh; khong co thi None."""
    if template_id:
        gan = PhoiTheoTemplate.objects.select_related("mau").filter(certificate_template_id=template_id).first()
        if gan:
            return gan.mau
    return MauPhoi.objects.filter(la_mac_dinh=True).first()


def tao_phien_ban(mau, anh_slug, vi_tri, nguoi="", ghi_chu=""):
    """Tao phien ban moi (so tang dan) va dat lam phien ban hien tai cua mau."""
    with transaction.atomic():
        mau = MauPhoi.objects.select_for_update().get(pk=mau.pk)
        so = (mau.phien_ban.aggregate(m=Max("so"))["m"] or 0) + 1
        pb = PhienBanPhoi.objects.create(
            mau=mau, so=so, anh_slug=anh_slug, vi_tri=vi_tri or {}, tao_boi=nguoi or "", ghi_chu=ghi_chu or "",
        )
        mau.phien_ban_hien_tai = pb
        mau.save(update_fields=["phien_ban_hien_tai"])
    return pb


def ghim_chung_chi(verify_uuid, phien_ban):
    """Ghi phien ban phoi cho chung chi (chi ghi lan dau). Tra ve phien ban da ghim."""
    if not verify_uuid or phien_ban is None:
        return phien_ban
    try:
        with transaction.atomic():
            ban_ghi, _ = PhoiChungChi.objects.get_or_create(
                verify_uuid=verify_uuid, defaults={"phien_ban": phien_ban},
            )
    except IntegrityError:
        ban_ghi = PhoiChungChi.objects.get(verify_uuid=verify_uuid)
    return ban_ghi.phien_ban


def phien_ban_da_ghim(verify_uuid):
    if not verify_uuid:
        return None
    ban_ghi = PhoiChungChi.objects.select_related("phien_ban__mau").filter(verify_uuid=verify_uuid).first()
    return ban_ghi.phien_ban if ban_ghi else None


def phien_ban_hien_tai_cho_template(template_id):
    mau = mau_cho_template(template_id)
    if mau and mau.phien_ban_hien_tai_id:
        return PhienBanPhoi.objects.select_related("mau").get(pk=mau.phien_ban_hien_tai_id)
    return None
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.9. Tạo file `cusc_cert/filters.py`

**Mục đích:** Hai bước filter: đưa phôi + vị trí vào trang chứng chỉ, tạo mã QR (chứng chỉ thật).

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/filters.py" << 'CUSC_EOF'
import base64
import io
import logging

import qrcode
from django.urls import NoReverseMatch, reverse
from openedx_filters import PipelineStep

from . import services

log = logging.getLogger(__name__)


def make_qr_data_uri(url):
    """Tao anh QR (PNG, data URI) tu duong dan xac thuc."""
    if not url:
        return None
    qr = qrcode.QRCode(version=2, box_size=4, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def is_preview(context):
    """Preview trong Studio dung chung chi tam, chua luu (khong co pk), verify_uuid ngau nhien."""
    certificate = context.get("user_certificate")
    return certificate is None or getattr(certificate, "pk", None) is None


def luu_url(ma):
    try:
        return reverse("cusc_cert:luu_vi_tri", kwargs={"ma": ma})
    except NoReverseMatch:
        return "/api/cusc-cert/v1/phoi/%s/vi-tri/" % ma


class AddCertificateQrCode(PipelineStep):
    """
    CertificateRenderStarted: them certificate_verify_url (share_url cua Open edX)
    va certificate_qr_data_uri. Preview: ca hai la None, khong sinh QR/URL gia.
    """

    def run_filter(self, context, custom_template, **kwargs):  # pylint: disable=arguments-differ
        if is_preview(context):
            context["certificate_verify_url"] = None
            context["certificate_qr_data_uri"] = None
        else:
            verify_url = context.get("share_url")
            context["certificate_verify_url"] = verify_url
            try:
                context["certificate_qr_data_uri"] = make_qr_data_uri(verify_url)
            except Exception:  # pylint: disable=broad-except
                log.exception("CUSC QR: khong tao duoc QR cho %s", verify_url)
                context["certificate_qr_data_uri"] = None
        return {"context": context, "custom_template": custom_template}


class AddCuscLayout(PipelineStep):
    """
    CertificateRenderStarted: them context["cusc_layout"] = phoi + vi tri cho template CUSC.

    - Chung chi da cap: dung phien ban phoi da ghim luc cap (doi phoi sau nay khong anh huong).
      Chua ghim (cap truoc khi cai plugin) thi ghim phien ban hien tai ngay luc nay.
    - Preview: phien ban hien tai cua phoi gan cho template dang duoc chon (khong ghim).
    - Khong co phoi nao: cusc_layout = None, template dung vi tri mac dinh.
    """

    def run_filter(self, context, custom_template, **kwargs):  # pylint: disable=arguments-differ
        layout = None
        try:
            template_id = getattr(custom_template, "id", None)
            hien_tai = services.phien_ban_hien_tai_cho_template(template_id)
            pb = hien_tai
            if not is_preview(context):
                uuid = getattr(context.get("user_certificate"), "verify_uuid", "") or ""
                pb = services.phien_ban_da_ghim(uuid) or services.ghim_chung_chi(uuid, hien_tai)
            if pb is not None:
                mau = pb.mau
                layout = {
                    "ma": mau.ma,
                    "ten": mau.ten,
                    "phien_ban": pb.so,
                    "anh": pb.anh_slug,
                    "vi_tri": pb.vi_tri or {},
                    "la_hien_tai": bool(mau.phien_ban_hien_tai_id == pb.id),
                    "phien_ban_hien_tai": hien_tai.so if (hien_tai is not None and hien_tai.mau_id == mau.id) else None,
                    "luu_url": luu_url(mau.ma),
                }
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC layout: khong doc duoc phoi")
            layout = None
        context["cusc_layout"] = layout
        return {"context": context, "custom_template": custom_template}
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.10. Tạo file `cusc_cert/signals.py`

**Mục đích:** Chứng chỉ chuyển sang `downloadable` thì ghi lại phiên bản phôi lúc cấp.

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/signals.py" << 'CUSC_EOF'
import logging

from django.db.models.signals import post_save

from . import services

log = logging.getLogger(__name__)


def ghim_khi_cap(sender, instance, **kwargs):  # pylint: disable=unused-argument
    """Chung chi chuyen sang downloadable: ghim phien ban phoi hien tai (giu phoi luc cap)."""
    try:
        if getattr(instance, "status", "") != "downloadable" or not getattr(instance, "verify_uuid", ""):
            return
        if services.phien_ban_da_ghim(instance.verify_uuid):
            return
        from lms.djangoapps.certificates.api import get_certificate_template  # pylint: disable=import-outside-toplevel
        template = get_certificate_template(instance.course_id, instance.mode, None)
        pb = services.phien_ban_hien_tai_cho_template(getattr(template, "id", None))
        services.ghim_chung_chi(instance.verify_uuid, pb)
    except Exception:  # pylint: disable=broad-except
        log.exception("CUSC layout: khong ghim duoc phoi cho chung chi %s", getattr(instance, "verify_uuid", ""))


def ket_noi():
    try:
        from lms.djangoapps.certificates.models import GeneratedCertificate  # pylint: disable=import-outside-toplevel
    except Exception:  # pylint: disable=broad-except
        log.warning("CUSC layout: khong tim thay GeneratedCertificate, bo qua signal")
        return
    post_save.connect(ghim_khi_cap, sender=GeneratedCertificate, dispatch_uid="cusc_cert_ghim_khi_cap")
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.11. Tạo file `cusc_cert/views.py`

**Mục đích:** API nút **Lưu vị trí** (chỉ staff).

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/views.py" << 'CUSC_EOF'
import json

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from . import services
from .models import MauPhoi, PhienBanPhoi
from .vi_tri import ViTriKhongHopLe, lam_sach


@require_POST
def luu_vi_tri(request, ma):
    """Luu vi tri tu che do ?chinh=1: tao phien ban moi cho mau phoi (chi nhan vien)."""
    user = request.user
    if not (user.is_authenticated and user.is_staff):
        return JsonResponse({"ok": False, "loi": "Chỉ nhân viên (staff) được lưu vị trí."}, status=403)
    mau = get_object_or_404(MauPhoi, ma=ma)
    try:
        du_lieu = json.loads(request.body.decode("utf-8") or "{}")
        vi_tri = lam_sach(du_lieu.get("vi_tri"))
    except (ValueError, ViTriKhongHopLe) as loi:
        return JsonResponse({"ok": False, "loi": "Vị trí không hợp lệ: %s" % loi}, status=400)
    goc = mau.phien_ban_hien_tai
    tu = du_lieu.get("tu_phien_ban")
    if tu:
        goc = PhienBanPhoi.objects.filter(mau=mau, so=tu).first() or goc
    if goc is None:
        return JsonResponse({"ok": False, "loi": "Mẫu phôi chưa có phiên bản nào (chưa có ảnh)."}, status=400)
    pb = services.tao_phien_ban(
        mau, goc.anh_slug, vi_tri, nguoi=user.get_username(), ghi_chu="Lưu từ chế độ chỉnh (từ phiên bản %s)" % goc.so,
    )
    return JsonResponse({"ok": True, "ma": mau.ma, "phien_ban": pb.so})
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.12. Tạo file `cusc_cert/urls.py`

**Mục đích:** Đường dẫn `v1/phoi/<mã>/vi-tri/`.

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/urls.py" << 'CUSC_EOF'
from django.urls import path

from . import views

app_name = "cusc_cert"

urlpatterns = [
    path("v1/phoi/<slug:ma>/vi-tri/", views.luu_vi_tri, name="luu_vi_tri"),
]
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.13. Tạo file `cusc_cert/admin.py` (3 khung)

**Mục đích:** trang Django Admin: Mẫu phôi (tải ảnh phôi), Phiên bản, Phôi theo template, Phôi của chứng chỉ. File dài nên chia **3 khung, dán đủ cả 3 theo thứ tự**: khung (a) tạo file (`cat >`), khung (b) và (c) **nối thêm** (`cat >>`).

**Khung (a)**

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/admin.py" << 'CUSC_EOF'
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


CUSC_EOF
```

**Khung (b)**

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat >> "$D/cusc_cert/admin.py" << 'CUSC_EOF'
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


CUSC_EOF
```

**Khung (c)**

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat >> "$D/cusc_cert/admin.py" << 'CUSC_EOF'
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
CUSC_EOF
```

**Kết quả đúng:** 3 khung đều không in gì. **Thiếu khung nào** thì lúc build sẽ lỗi `ImportError ... cusc_cert` (xem Phần 13). Dán lại thì dán **lại từ khung (a)**.

### Bước 1.14. Tạo file `cusc_cert/management/commands/cusc_cert_chuyen_du_lieu.py`

**Mục đích:** Lệnh chuyển dữ liệu phôi cũ (Site configurations) sang plugin. Máy cài mới không cần chạy, chỉ cần có file.

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/management/commands/cusc_cert_chuyen_du_lieu.py" << 'CUSC_EOF'
from django.core.management.base import BaseCommand

from cusc_cert import edx, services
from cusc_cert.models import MauPhoi
from cusc_cert.vi_tri import ViTriKhongHopLe, lam_sach


class Command(BaseCommand):
    help = ("Chuyen phoi + vi tri tu Site configurations (cusc_phoi, cusc_phoi_dang_dung) sang plugin cusc_cert, "
            "roi ghim phoi dang dung cho cac chung chi da cap. Chay lai nhieu lan khong sao.")

    def handle(self, *args, **options):
        cfg, dang = None, ""
        for sc in edx.site_configuration_model().objects.filter(enabled=True):
            sv = sc.site_values or {}
            if sv.get("cusc_phoi"):
                cfg, dang = sv.get("cusc_phoi"), sv.get("cusc_phoi_dang_dung", "") or ""
                break
        if not isinstance(cfg, dict) or not cfg:
            self.stdout.write("Khong thay \"cusc_phoi\" trong Site configurations dang bat. Tao phoi mac dinh v3.")
            cfg, dang = {"v3": {"anh": "cusc-phoi-v3", "vi_tri": {}}}, "v3"

        for ma, p in cfg.items():
            p = p if isinstance(p, dict) else {}
            mau, moi = MauPhoi.objects.get_or_create(ma=ma, defaults={"ten": "Phôi %s" % ma})
            if mau.phien_ban_hien_tai_id:
                self.stdout.write("PHOI %s: da co phien ban %s, bo qua" % (ma, mau.phien_ban_hien_tai.so))
                continue
            try:
                vi_tri = lam_sach(p.get("vi_tri") or {}, day_du=False)
            except ViTriKhongHopLe as loi:
                self.stdout.write("PHOI %s: vi tri sai (%s), dung vi tri mac dinh" % (ma, loi))
                vi_tri = {}
            pb = services.tao_phien_ban(mau, p.get("anh") or "cusc-phoi-%s" % ma, vi_tri,
                                        ghi_chu="Chuyển từ Site configurations")
            self.stdout.write("PHOI %s: %s, phien ban %s, anh %s, %s o" % (
                ma, "tao moi" if moi else "them phien ban", pb.so, pb.anh_slug, len(vi_tri)))

        if dang and not MauPhoi.objects.filter(la_mac_dinh=True).exists():
            mau = MauPhoi.objects.filter(ma=dang).first()
            if mau:
                mau.la_mac_dinh = True
                mau.save()
        mac_dinh = MauPhoi.objects.filter(la_mac_dinh=True).first()
        self.stdout.write("MAC DINH: %s" % (mac_dinh.ma if mac_dinh else "chua co"))

        so_ghim = 0
        if mac_dinh and mac_dinh.phien_ban_hien_tai_id:
            pb = mac_dinh.phien_ban_hien_tai
            for cert in edx.generated_certificate_model().objects.filter(status="downloadable").exclude(verify_uuid=""):
                if services.phien_ban_da_ghim(cert.verify_uuid) is None:
                    services.ghim_chung_chi(cert.verify_uuid, pb)
                    so_ghim += 1
        self.stdout.write("GHIM: %s chung chi da cap -> phoi dang dung" % so_ghim)
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.15. Tạo file `cusc_cert/migrations/0001_initial.py`

**Mục đích:** Tạo 4 bảng của plugin.

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cat > "$D/cusc_cert/migrations/0001_initial.py" << 'CUSC_EOF'
# Generated by Django 5.2.19 on 2026-11-10 01:37

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="MauPhoi",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "ma",
                    models.SlugField(
                        help_text="Ví dụ: v3, v4, khoa-ai-2026",
                        unique=True,
                        verbose_name="Mã phôi",
                    ),
                ),
                ("ten", models.CharField(max_length=200, verbose_name="Tên")),
                (
                    "la_mac_dinh",
                    models.BooleanField(
                        default=False,
                        help_text="Dùng cho template chưa gán phôi riêng. Chỉ một phôi là mặc định.",
                        verbose_name="Phôi mặc định",
                    ),
                ),
                (
                    "tao_luc",
                    models.DateTimeField(auto_now_add=True, verbose_name="Tạo lúc"),
                ),
            ],
            options={
                "verbose_name": "Mẫu phôi",
                "verbose_name_plural": "Mẫu phôi",
                "ordering": ["ma"],
            },
        ),
        migrations.CreateModel(
            name="PhienBanPhoi",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("so", models.PositiveIntegerField(verbose_name="Phiên bản số")),
                (
                    "anh_slug",
                    models.SlugField(
                        help_text="Asset slug trong Certificate template assets (vd cusc-phoi-v4).",
                        max_length=255,
                        verbose_name="Slug ảnh phôi",
                    ),
                ),
                (
                    "vi_tri",
                    models.JSONField(
                        blank=True, default=dict, verbose_name="Vị trí các ô"
                    ),
                ),
                (
                    "tao_luc",
                    models.DateTimeField(auto_now_add=True, verbose_name="Tạo lúc"),
                ),
                (
                    "tao_boi",
                    models.CharField(
                        blank=True, default="", max_length=150, verbose_name="Tạo bởi"
                    ),
                ),
                (
                    "ghi_chu",
                    models.CharField(
                        blank=True, default="", max_length=255, verbose_name="Ghi chú"
                    ),
                ),
                (
                    "mau",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="phien_ban",
                        to="cusc_cert.mauphoi",
                        verbose_name="Mẫu phôi",
                    ),
                ),
            ],
            options={
                "verbose_name": "Phiên bản phôi",
                "verbose_name_plural": "Phiên bản phôi",
                "ordering": ["mau", "-so"],
                "unique_together": {("mau", "so")},
            },
        ),
        migrations.AddField(
            model_name="mauphoi",
            name="phien_ban_hien_tai",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="+",
                to="cusc_cert.phienbanphoi",
                verbose_name="Phiên bản hiện tại",
            ),
        ),
        migrations.CreateModel(
            name="PhoiChungChi",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "verify_uuid",
                    models.CharField(
                        max_length=32, unique=True, verbose_name="Mã xác thực chứng chỉ"
                    ),
                ),
                (
                    "gan_luc",
                    models.DateTimeField(auto_now_add=True, verbose_name="Gắn lúc"),
                ),
                (
                    "phien_ban",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="chung_chi",
                        to="cusc_cert.phienbanphoi",
                        verbose_name="Phiên bản phôi",
                    ),
                ),
            ],
            options={
                "verbose_name": "Phôi của chứng chỉ đã cấp",
                "verbose_name_plural": "Phôi của chứng chỉ đã cấp",
            },
        ),
        migrations.CreateModel(
            name="PhoiTheoTemplate",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "certificate_template_id",
                    models.PositiveIntegerField(
                        help_text="Template trong Django Admin › Certificates › Certificate templates.",
                        unique=True,
                        verbose_name="Certificate template (id)",
                    ),
                ),
                (
                    "mau",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="gan_template",
                        to="cusc_cert.mauphoi",
                        verbose_name="Mẫu phôi",
                    ),
                ),
            ],
            options={
                "verbose_name": "Phôi theo template",
                "verbose_name_plural": "Phôi theo template",
            },
        ),
    ]
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 1.16. Kiểm tra đủ và đúng 18 file

**Mục đích:** Đối chiếu từng file với bản đang chạy bằng md5.

```bash
D="$(tutor plugins printroot)/cusc_certificate_templates/cusc_certificate/cusc-certificate"
cd "$D" && md5sum -c << 'CUSC_EOF'
d177ba3a079c360f3100678080eeab92  cusc_cert/admin.py
e152b857f5e482504462f51f51147d50  cusc_cert/apps.py
270268386095bc354254ee113b1fcf40  cusc_cert/edx.py
d5b5944a728c66d4cfe81a5e48118544  cusc_cert/filters.py
3aee8b6c8f11c1fc09af78856cb98ac8  cusc_cert/management/commands/cusc_cert_chuyen_du_lieu.py
12492273133f108a7a60a54b0bd42173  cusc_cert/migrations/0001_initial.py
dec2ecd407f1cc512969111ee8ea1508  cusc_cert/models.py
82fba76ce02d06ad403ddc2d479f48b5  cusc_cert/services.py
262990810b28e3e44bd5b915f37d8f1e  cusc_cert/settings.py
1d4181962c89888701802db964fe106e  cusc_cert/signals.py
bd9cf61481142b7bcb2cb56b3725d713  cusc_cert/urls.py
5a707f121dadcc4e3e6797d1cbfd2f71  cusc_cert/vi_tri.py
22fad41892e87faa380f339d6f1f2923  cusc_cert/views.py
fef0070fa53c01cc252aa501e7b7d319  setup.py
CUSC_EOF
python3 -m py_compile $(find "$D" -name "*.py") && echo "SO FILE: $(find "$D" -name '*.py' -not -path '*__pycache__*' | wc -l)"; cd ~
```

**Kết quả đúng:** 14 dòng `: OK`, dòng cuối `SO FILE: 18`. Dòng nào `FAILED` thì dán lại bước tạo file đó (admin.py thì dán lại cả 3 khung).

### Bước 1.17. Tạo và bật plugin Tutor `cusc_certificate`

**Mục đích:** Bật 3 cờ chứng chỉ (LMS) + 1 cờ (Studio), đưa gói `cusc-certificate` vào image.

```bash
cat > "$(tutor plugins printroot)/cusc_certificate.py" << 'CUSC_EOF'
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
CUSC_EOF
```

```bash
python3 -m py_compile "$(tutor plugins printroot)/cusc_certificate.py" && tutor plugins enable cusc_certificate && tutor config save
```

**Kết quả đúng:** lệnh 2 in `Plugin cusc_certificate enabled`, `Configuration saved`, `Environment generated`.

### Bước 1.18. Kiểm tra trước khi build

**Mục đích:** Gói đã được chép vào thư mục build và Dockerfile có lệnh cài.

```bash
E="$(tutor config printroot)/env/build/openedx"; echo "== 1"; find "$E/cusc_certificate/cusc-certificate" -name setup.py; echo "== 2"; grep -n 'cusc-certificate' "$E/Dockerfile"
```

**Kết quả đúng:** `== 1`: `.../cusc_certificate/cusc-certificate/setup.py`. `== 2`: 2 dòng `COPY --link cusc_certificate/cusc-certificate /tmp/cusc-certificate` và `RUN ... install /tmp/cusc-certificate`.

### Bước 1.19. Build image và khởi động lại

**Mục đích:** Cài gói vào image. Build cần mạng, chạy lâu (10–30 phút). Lệnh DNS mất tác dụng sau mỗi lần tắt máy nên luôn chạy kèm (card mạng tên khác `enp0s3` thì đổi theo `ip -br a`).

```bash
tutor config save && sudo resolvectl dns enp0s3 1.1.1.1 8.8.8.8 && tutor images build openedx-dev
```

```bash
tutor dev stop && tutor dev start -d
```

**Kết quả đúng:** build không có `ERROR`; các dịch vụ `Started`. Lỗi mạng/ổ đĩa khi build: xem Phần 13.

### Bước 1.20. Tạo bảng của plugin (migrate)

**Mục đích:** Tạo 4 bảng `cusc_cert`. Chờ LMS lên khoảng 30 giây trước khi chạy.

```bash
tutor dev exec lms ./manage.py lms migrate cusc_cert
```

**Kết quả đúng:** `Applying cusc_cert.0001_initial... OK`. Các dòng `WARNING ... BLOCK_STRUCTURES_SETTINGS` là bình thường.

### Bước 1.21. Kiểm tra plugin trong LMS và Studio

**Mục đích:** Gói đã cài, filter render đã gắn, cờ đã bật.

```bash
tutor dev exec -T lms pip show cusc-certificate qrcode 2>/dev/null | grep -E '^(Name|Version)'
```

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from django.conf import settings as s; from django.urls import reverse; c = s.OPEN_EDX_FILTERS_CONFIG; print('RENDER :', c.get('org.openedx.learning.certificate.render.started.v1')); print('URL    :', reverse('cusc_cert:luu_vi_tri', kwargs={'ma': 'cusc-2026'})); print('FLAGS  :', [s.FEATURES.get(k) for k in ('CERTIFICATES_HTML_VIEW', 'CERTIFICATES_INSTRUCTOR_GENERATION', 'CUSTOM_CERTIFICATE_TEMPLATES_ENABLED')])" 2>/dev/null
```

```bash
tutor dev exec -T cms ./manage.py cms shell -c "from django.conf import settings; print('CMS CERTIFICATES_HTML_VIEW', settings.FEATURES.get('CERTIFICATES_HTML_VIEW'))" 2>/dev/null
```

**Kết quả đúng:** 

- Lệnh 1: `Name: cusc-certificate` / `Version: 2.1.0` và `Name: qrcode` / `Version: 8.2`.
- Lệnh 2: `RENDER : {'fail_silently': False, 'pipeline': ['cusc_cert.filters.AddCuscLayout', 'cusc_cert.filters.AddCertificateQrCode']}`, `URL    : /api/cusc-cert/v1/phoi/cusc-2026/vi-tri/`, `FLAGS  : [True, True, True]`.
- Lệnh 3: `CMS CERTIFICATES_HTML_VIEW True`.
- Các dòng "objects could not be automatically imported" là thông báo bình thường của shell. Django Admin (`http://local.openedx.io:8000/admin/`) có thêm mục **CUSC - Chứng chỉ (phôi, vị trí, QR)**.

### Bước 1.22. Sao lưu plugin chứng chỉ

**Mục đích:** Giữ bản plugin để cài lại hoặc chuyển máy.

```bash
mkdir -p ~/cusc_certificate_v21 && cp "$(tutor plugins printroot)/cusc_certificate.py" ~/cusc_certificate_v21/ && cp -a "$(tutor plugins printroot)/cusc_certificate_templates" ~/cusc_certificate_v21/ && cd ~ && tar -czf cusc_certificate_v21.tar.gz cusc_certificate_v21 && sha256sum ~/cusc_certificate_v21.tar.gz
```

**Kết quả đúng:** 1 dòng mã SHA256. Ghi lại vào nhật ký.

**Snapshot:** `ChungChi_Plugin_v21`.

---

## Phần 2. Phôi CUSC 2026, người ký, template (Studio + Django Admin)

Làm trên trình duyệt Windows, **cửa sổ thường, đăng nhập admin** (`http://local.openedx.io:8000/login`). Phôi 2026 là bản **tiếng Anh**, đã in sẵn logo, tiêu đề, các nhãn; hệ thống chỉ điền chữ vào chỗ trống. Một template dùng chung cho mọi khóa, cả honor lẫn verified.

### Bước 2.1. Thêm chế độ `honor` cho khóa

**Mục đích:** Khóa chỉ có `audit` thì không cấp chứng chỉ. `honor` = miễn phí, có chứng chỉ. Khóa khác thì đổi mã khóa.

```bash
tutor dev exec lms ./manage.py lms shell -c "
from opaque_keys.edx.keys import CourseKey
from openedx.core.djangoapps.content.course_overviews.models import CourseOverview
from common.djangoapps.course_modes.models import CourseMode
k = CourseKey.from_string('course-v1:OpenedX+DemoX+DemoCourse')
m, moi = CourseMode.objects.get_or_create(course=CourseOverview.get_from_id(k), mode_slug='honor', defaults={'mode_display_name': 'Honor', 'min_price': 0, 'currency': 'usd'})
print('honor:', 'TAO MOI' if moi else 'DA CO')
print('Cac che do:', [x.mode_slug for x in CourseMode.objects.filter(course_id=k)])
" 2>/dev/null
```

**Kết quả đúng:** `honor: TAO MOI` (hoặc `DA CO`) và `Cac che do:` có `honor`. Nếu còn `audit` thì học viên ghi danh có thể vào audit (không có chứng chỉ); lệnh test nhanh ở Phần 12 tự chuyển sang honor.

### Bước 2.2. Người ký và kích hoạt chứng chỉ (Studio)

**Mục đích:** Khai người ký in trên phôi và bật chứng chỉ cho khóa.

1. Mở trang chứng chỉ của khóa (Authoring MFE):

```text
http://apps.local.openedx.io:2001/authoring/course/course-v1:OpenedX+DemoX+DemoCourse/certificates
```

2. Góc phải phải ghi **admin**. Bấm **Add your first certificate** (hoặc ✏️ ở khối có sẵn), điền:

| Ô | Điền |
|---|---|
| Course title | để trống (dùng tên khóa) |
| Signatory **Name** | `Lê Hoàng Thảo` |
| Signatory **Title** | `Director` (tiếng Anh, in hoa trên phôi) |
| Signatory **Organization** | `CUSC` (không in lên phôi) |
| Signature image | bỏ trống khi chạy thử; có chữ ký thật thì tải PNG nền trong suốt |

3. Bấm **Create** (hoặc **Save**) → bấm **Activate**.
4. **Chỉ được có 1 khối *Certificate details*.** Nếu thấy 2 khối giống nhau (cấu hình bị trùng): bấm 🗑 ở khối **thứ 2** → **Delete** → F5. Nếu nút **Activate** hiện lại thì bấm Activate.

**Kết quả đúng:** chỉ 1 khối *Certificate details*, Signatory 1 ghi `Title Director`, trên cùng có nút **Deactivate** (đang kích hoạt). Quên Activate thì mở chứng chỉ báo *Cannot Find Certificate*.

### Bước 2.3. Đơn vị đào tạo và thời lượng (Advanced settings)

**Mục đích:** Hai giá trị in vào ô TRAINING ORGANIZATION và TRAINING DURATION (tiếng Anh vì phôi tiếng Anh).

1. Mở:

```text
http://apps.local.openedx.io:2001/authoring/course/course-v1:OpenedX+DemoX+DemoCourse/settings/advanced
```

2. **Ctrl+F** tìm `Certificate Web/HTML View Overrides`. Bấm vào ô, **xóa hết** nội dung cũ, dán:

```json
{"cusc_don_vi": "Cantho University Software Center", "cusc_thoi_luong": "40 Training Hours"}
```

3. Bấm **Save changes** (thanh dưới cùng). F5 kiểm tra ô vẫn còn đúng đoạn trên.

| Khóa | In vào ô |
|---|---|
| `cusc_don_vi` | TRAINING ORGANIZATION |
| `cusc_thoi_luong` | TRAINING DURATION (gõ theo khóa, vd `3 Months`) |

Dùng dấu ngoặc kép thẳng `"`. Ô nào không khai thì để trống trên phôi. Ô này còn giá trị tiếng Việt cũ (vd `40 giờ`) thì phôi sẽ in tiếng Việt.

**Kết quả đúng:** thanh xanh báo đã lưu.

### Bước 2.4. Tạo mẫu phôi CUSC 2026 (Django Admin)

**Mục đích:** Tải ảnh phôi lên plugin và đặt làm phôi mặc định.

1. Mở:

```text
http://local.openedx.io:8000/admin/cusc_cert/mauphoi/add/
```

| Ô | Điền |
|---|---|
| **Mã phôi** | `cusc-2026` |
| **Tên** | `Phôi CUSC 2026` |
| **Phôi mặc định** | ✓ |
| **Tải ảnh phôi mới** | **Chọn tệp** → `BoCaiDat_ChungChi_CUSC\2_PhoiChung\cusc_phoi_2026_en.jpg` |

2. Bấm **SAVE**. Link báo 404 là chưa migrate `cusc_cert` (Phần 1) hoặc plugin chưa cài.

**Kết quả đúng:** thông báo *"Đã tạo phiên bản 1 với ảnh cusc-phoi-cusc-2026…"*; danh sách Mẫu phôi có `cusc-2026`, cột **Phôi mặc định** ✓. Plugin tự tạo asset `cusc-phoi-cusc-2026`. Vị trí, cỡ chữ các ô đã có sẵn theo phôi 2026, **không cần kéo**.

### Bước 2.5. Tạo 2 template chứng chỉ (Django Admin)

**Mục đích:** Template HTML dùng chung, điền chữ lên phôi đang dùng.

**a) Copy template:** chuột phải `2_PhoiChung\cusc_phoi_chung_plugin.html` → **Open with** → **Notepad** (**không bấm đúp**). **Ctrl+F** tìm `ma_so` phải thấy, tìm `xm-nut` cũng phải thấy (bản có trang xác minh). **Ctrl+A**, **Ctrl+C**.

**b) Bản honor:** mở

```text
http://local.openedx.io:8000/admin/certificates/certificatetemplate/add/
```

| Ô | Điền |
|---|---|
| **Name** | `CUSC Phoi chung - honor` |
| **Description** | `Phoi CUSC 2026, moi khoa` |
| **Template** | bấm vào ô → **Ctrl+V** |
| **Organization id** | `None` |
| **Course key** | để trống |
| **Mode** | **honor** |
| **Is active** | ✓ (**bắt buộc**) |
| **Language** | `All Languages` |

Bấm **SAVE**.

**c) Bản verified:** mở lại link ở (b), điền y hệt (Template vẫn **Ctrl+V**), chỉ khác **Name** `CUSC Phoi chung - verified` và **Mode** **verified**. Bấm **SAVE**.

**d)** Danh sách còn template cũ nào đang ✓ *Is active* (khác 2 bản trên) thì mở ra → **bỏ tick Is active** → SAVE. **Không** bấm Delete.

**Kết quả đúng:** danh sách `http://local.openedx.io:8000/admin/certificates/certificatetemplate/` có `CUSC Phoi chung - honor` và `CUSC Phoi chung - verified`, cả hai ✓ *Is active*.

### Bước 2.6. Đặt tên hệ thống CUSC Academy

**Mục đích:** Tên hiện trên dải xanh *Chứng chỉ hợp lệ* của trang xác minh ("…trên hệ thống CUSC Academy"), đầu trang các trang xác thực và email. Chỉ restart, không tạo lại container.

```bash
tutor config save --set PLATFORM_NAME="CUSC Academy" && tutor dev restart lms cms
```

**Kết quả đúng:** chạy xong không báo lỗi. Muốn tên khác thì đổi chữ trong ngoặc kép.

### Bước 2.7. Kiểm tra khóa, template, phôi, ảnh phôi

**Mục đích:** Khóa sẵn sàng cấp chứng chỉ, chọn đúng template mới và phôi `cusc-2026`, ảnh phôi tải được.

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from opaque_keys.edx.keys import CourseKey; from xmodule.modulestore.django import modulestore; from common.djangoapps.course_modes.models import CourseMode; from lms.djangoapps.certificates.api import get_certificate_template; from cusc_cert.services import mau_cho_template; k = CourseKey.from_string('course-v1:OpenedX+DemoX+DemoCourse'); c = modulestore().get_course(k); print('CHE DO  :', [m.mode_slug for m in CourseMode.objects.filter(course_id=k)]); print('KICH HOAT:', [x.get('is_active') for x in (c.certificates or {}).get('certificates', [])]); t = get_certificate_template(k, 'honor', None); m = mau_cho_template(t.id if t else None); print('TEMPLATE:', t.name if t else None, '| plugin:', bool(t) and 'cusc_layout' in t.template); print('PHOI    :', m.ma if m else None, '| phien ban:', m.phien_ban_hien_tai.so if m and m.phien_ban_hien_tai_id else None)" 2>/dev/null
```

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from lms.djangoapps.certificates.models import CertificateTemplateAsset as A, CertificateTemplate as T; [print('ASSET', a.asset_slug, a.asset.url) for a in A.objects.all()]; [print('TEMPLATE', t.id, t.name, '| trang xac minh:', 'xm-nut' in t.template) for t in T.objects.filter(is_active=True)]" 2>/dev/null
```

**Kết quả đúng:** 

- `CHE DO  :` có `honor`; `KICH HOAT: [True]` (**đúng 1** giá trị; 2 giá trị là bị trùng, xem Bước 2.2).
- `TEMPLATE: CUSC Phoi chung - honor | plugin: True`; `PHOI    : cusc-2026 | phien ban: 1`.
- Lệnh 2 có `ASSET cusc-phoi-cusc-2026 /media/certificate_template_assets/<số>/cusc_phoi_2026_en.jpg`. Kiểm tra tải được (thay đường dẫn vừa in):

```bash
curl -s --resolve local.openedx.io:8000:127.0.0.1 -o /dev/null -w '%{http_code} %{size_download}B\n' http://local.openedx.io:8000/media/certificate_template_assets/1/cusc_phoi_2026_en.jpg
```

  phải ra `200 655912B`.
- Lệnh 2 còn có 2 dòng `TEMPLATE ... CUSC Phoi chung - honor/verified | trang xac minh: True`. `False` là dán template bản cũ: dán lại bản mới (Bước 2.5).

### Bước 2.8. Xem trước chứng chỉ (Preview)

**Mục đích:** Nhìn phôi đã điền chữ mà **không cấp chứng chỉ thật**.

Cửa sổ admin, mở:

```text
http://local.openedx.io:8000/certificates/course/course-v1:OpenedX+DemoX+DemoCourse?preview=honor&chinh=1
```

`&chinh=1` hiện tên mẫu và bảng chỉnh vị trí (chỉ admin thấy). Preview **không có QR** là đúng (QR chỉ có ở chứng chỉ thật).

**Kết quả đúng:** đúng như ảnh `MauKetQua_ChungChi.png`: tên khóa in hoa ở giữa; TRAINING ORGANIZATION `Cantho University Software Center`; TRAINING DURATION `40 Training Hours`; AUTHORIZED SIGNATORY `DIRECTOR` · `Lê Hoàng Thảo`; bảng bên phải ghi **"Phôi CUSC 2026 – mã cusc-2026, phiên bản 1"**.

> **Không** cấp chứng chỉ thử bằng lệnh (`generate_course_certificate`) ở giai đoạn này. Chứng chỉ cấp trước khi cài xác thực sẽ **giữ nguyên**, tài khoản đó về sau bấm nút sẽ thấy "đã được cấp" mà không qua xác thực. Chứng chỉ thật được test ở Phần 12.

**Snapshot:** `ChungChiPhoi2026_OK`.

---

## Phần 3. Tạo mã nguồn plugin xác thực `~/cusc-idv`

Mỗi bước tạo 1 file bằng `cat > ... << 'CUSC_EOF'`. Copy **cả khung**, từ dòng `cat` tới dòng `CUSC_EOF`. Đúng thì không in gì.

### Bước 3.1. Tạo thư mục và các file `__init__.py`

**Mục đích:** Cấu trúc thư mục của plugin; 4 file `__init__.py` để trống là đúng.

```bash
mkdir -p ~/cusc-idv/cusc_idv/migrations ~/cusc-idv/cusc_idv/templates/cusc_idv ~/cusc-idv/cusc_idv/management/commands ~/cusc-idv/trien-khai/mfe
touch ~/cusc-idv/cusc_idv/__init__.py ~/cusc-idv/cusc_idv/migrations/__init__.py ~/cusc-idv/cusc_idv/management/__init__.py ~/cusc-idv/cusc_idv/management/commands/__init__.py
```

**Kết quả đúng:** không in ra gì.

### Bước 3.2. Tạo file `setup.py`

**Mục đích:** Khai báo gói Python `cusc-idv` 0.6.3 và đăng ký plugin với LMS (entry point `lms.djangoapp`).

```bash
cat > ~/cusc-idv/setup.py << 'CUSC_EOF'
from setuptools import setup, find_packages

setup(
    name="cusc-idv",
    version="0.6.3",
    description="CUSC - Xac thuc danh tinh (CCCD) truoc khi cap chung chi",
    packages=find_packages(),
    include_package_data=True,
    # Can them (cai rieng, khong nang cap numpy):
    #   pip install --target vendor zxing-cpp==3.1.1
    entry_points={
        "lms.djangoapp": ["cusc_idv = cusc_idv.apps:CuscIdvConfig"],
    },
)
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.3. Tạo file `cusc_idv/apps.py`

**Mục đích:** Gắn plugin vào đường dẫn `/api/cusc-idv/` và nạp thông số mặc định.

```bash
cat > ~/cusc-idv/cusc_idv/apps.py << 'CUSC_EOF'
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
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.4. Tạo file `cusc_idv/settings.py`

**Mục đích:** Thông số mặc định: thư mục lưu ảnh, dung lượng ảnh (upload 5 MB, lưu 2000px), số lần nộp/ngày, tuổi tối thiểu, tên nhóm Giáo vụ, thời hạn xác thực (100 năm), email chúc mừng.

```bash
cat > ~/cusc-idv/cusc_idv/settings.py << 'CUSC_EOF'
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
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.5. Tạo file `cusc_idv/urls.py`

**Mục đích:** Các đường dẫn: `xac-thuc/`, `duyet/`, `chung-chi/` và các API.

```bash
cat > ~/cusc-idv/cusc_idv/urls.py << 'CUSC_EOF'
from django.urls import path

from . import views, views_cert, views_review

app_name = "cusc_idv"

urlpatterns = [
    # Hoc vien
    path("xac-thuc/", views.verify_page, name="verify_page"),
    path("v1/status/", views.StatusView.as_view(), name="status"),
    path("v1/scan-qr/", views.ScanQrView.as_view(), name="scan_qr"),
    path("v1/submit/", views.SubmitView.as_view(), name="submit"),
    path("chung-chi/", views_cert.certificate_request, name="certificate_request"),
    # Nguoi duyet (Quan tri he thong, Giao vu)
    path("duyet/", views_review.review_list, name="review_list"),
    path("duyet/<int:pk>/", views_review.review_detail, name="review_detail"),
    path("v1/image/<int:pk>/<str:field>/", views.image_view, name="image"),
]
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.6. Tạo file `cusc_idv/models.py`

**Mục đích:** Bảng hồ sơ `cusc_idv_identitysubmission` (có cột `phone_number`), ảnh lưu theo mã số học viên `u000092_tngoc_005/` với **tên file trùng mã hồ sơ** `HS-000016_mat-truoc.jpg`, bảng ghi nhận lời chúc mừng.

```bash
cat > ~/cusc-idv/cusc_idv/models.py << 'CUSC_EOF'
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
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.7. Tạo file `cusc_idv/migrations/0001_initial.py`

**Mục đích:** Tạo bảng hồ sơ.

```bash
cat > ~/cusc-idv/cusc_idv/migrations/0001_initial.py << 'CUSC_EOF'
# Generated by Django 5.2.13 on 2026-09-29 15:50

import cusc_idv.models
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='IdentitySubmission',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=255, verbose_name='Họ tên trên CCCD')),
                ('id_number', models.CharField(max_length=12, verbose_name='Số CCCD')),
                ('date_of_birth', models.DateField(verbose_name='Ngày sinh')),
                ('id_front', models.FileField(storage=cusc_idv.models.private_storage, upload_to=cusc_idv.models.upload_path, verbose_name='CCCD mặt trước')),
                ('id_back', models.FileField(storage=cusc_idv.models.private_storage, upload_to=cusc_idv.models.upload_path, verbose_name='CCCD mặt sau')),
                ('portrait', models.FileField(storage=cusc_idv.models.private_storage, upload_to=cusc_idv.models.upload_path, verbose_name='Ảnh chân dung')),
                ('status', models.CharField(choices=[('pending', 'Chờ duyệt'), ('approved', 'Đã duyệt'), ('rejected', 'Từ chối')], db_index=True, default='pending', max_length=20, verbose_name='Trạng thái')),
                ('reject_reason', models.TextField(blank=True, verbose_name='Lý do từ chối')),
                ('reviewed_at', models.DateTimeField(blank=True, null=True, verbose_name='Thời điểm duyệt')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Ngày gửi')),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('reviewed_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Người duyệt')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='cusc_idv_submissions', to=settings.AUTH_USER_MODEL, verbose_name='Học viên')),
            ],
            options={
                'verbose_name': 'Hồ sơ CCCD',
                'verbose_name_plural': 'Hồ sơ CCCD',
                'ordering': ['-created_at'],
            },
        ),
    ]
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.8. Tạo file `cusc_idv/migrations/0002_phone_number.py`

**Mục đích:** Thêm cột số điện thoại.

```bash
cat > ~/cusc-idv/cusc_idv/migrations/0002_phone_number.py << 'CUSC_EOF'
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cusc_idv', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='identitysubmission',
            name='phone_number',
            field=models.CharField(blank=True, default='', max_length=15, verbose_name='Số điện thoại'),
            preserve_default=False,
        ),
    ]
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.9. Tạo file `cusc_idv/migrations/0003_phone_e164.py`

**Mục đích:** Nới cột số điện thoại lên 16 ký tự, đổi số cũ `0912…` sang dạng `+84912…`.

```bash
cat > ~/cusc-idv/cusc_idv/migrations/0003_phone_e164.py << 'CUSC_EOF'
from django.db import migrations, models


def to_e164(apps, schema_editor):
    """So cu dang 0912345678 (Viet Nam) -> +84912345678."""
    S = apps.get_model('cusc_idv', 'IdentitySubmission')
    for sub in S.objects.exclude(phone_number='').exclude(phone_number__startswith='+'):
        p = sub.phone_number
        sub.phone_number = '+84' + (p[1:] if p.startswith('0') else p)
        sub.save(update_fields=['phone_number'])


class Migration(migrations.Migration):

    dependencies = [
        ('cusc_idv', '0002_phone_number'),
    ]

    operations = [
        migrations.AlterField(
            model_name='identitysubmission',
            name='phone_number',
            field=models.CharField(blank=True, max_length=16, verbose_name='Số điện thoại'),
        ),
        migrations.RunPython(to_e164, migrations.RunPython.noop),
    ]
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.10. Tạo file `cusc_idv/migrations/0004_v06_ten_anh_chuc_mung.py`

**Mục đích:** Cách đặt tên ảnh mới + bảng `cusc_idv_certificatecongrats`.

```bash
cat > ~/cusc-idv/cusc_idv/migrations/0004_v06_ten_anh_chuc_mung.py << 'CUSC_EOF'
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

import cusc_idv.models


class Migration(migrations.Migration):
    """0.6.0: dat ten anh theo ma so hoc vien + bang ghi nhan loi chuc mung chung chi.

    Khong doi du lieu cu: anh da luu giu nguyen ten cu (user_<id>/...).
    """

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('cusc_idv', '0003_phone_e164'),
    ]

    operations = [
        migrations.AlterField(
            model_name='identitysubmission',
            name='id_front',
            field=models.FileField(storage=cusc_idv.models.private_storage, upload_to=cusc_idv.models.upload_front, verbose_name='CCCD mặt trước'),
        ),
        migrations.AlterField(
            model_name='identitysubmission',
            name='id_back',
            field=models.FileField(storage=cusc_idv.models.private_storage, upload_to=cusc_idv.models.upload_back, verbose_name='CCCD mặt sau'),
        ),
        migrations.AlterField(
            model_name='identitysubmission',
            name='portrait',
            field=models.FileField(storage=cusc_idv.models.private_storage, upload_to=cusc_idv.models.upload_portrait, verbose_name='Ảnh chân dung'),
        ),
        migrations.CreateModel(
            name='CertificateCongrats',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('course_id', models.CharField(max_length=255, verbose_name='Khóa học')),
                ('emailed_at', models.DateTimeField(blank=True, null=True, verbose_name='Đã gửi email')),
                ('seen_at', models.DateTimeField(blank=True, null=True, verbose_name='Đã xem lời chúc mừng')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='cusc_idv_congrats', to=settings.AUTH_USER_MODEL, verbose_name='Học viên')),
            ],
            options={
                'verbose_name': 'Lời chúc mừng chứng chỉ',
                'verbose_name_plural': 'Lời chúc mừng chứng chỉ',
                'constraints': [models.UniqueConstraint(fields=('user', 'course_id'), name='cusc_idv_congrats_user_course')],
            },
        ),
    ]
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.11. Tạo file `cusc_idv/utils.py`

**Mục đích:** Hiển thị ngày giờ theo giờ Việt Nam.

```bash
cat > ~/cusc-idv/cusc_idv/utils.py << 'CUSC_EOF'
from datetime import timezone as dt_timezone
from zoneinfo import ZoneInfo

from django.utils import timezone

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


def vn_datetime(value):
    """Doi gio UTC sang gio Viet Nam, dang 11/10/2026 18:53."""
    if not value:
        return None
    if timezone.is_naive(value):
        value = timezone.make_aware(value, dt_timezone.utc)
    return timezone.localtime(value, VN_TZ).strftime("%d/%m/%Y %H:%M")


def vn_date(value):
    """Ngay dang 06/05/2004."""
    return value.strftime("%d/%m/%Y") if value else None
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.12. Tạo file `cusc_idv/qr.py`

**Mục đích:** Đọc mã QR trên mặt trước CCCD bằng zxing-cpp (thư viện nằm trong `~/cusc-idv/vendor`).

```bash
cat > ~/cusc-idv/cusc_idv/qr.py << 'CUSC_EOF'
"""Doc ma QR tren mat truoc CCCD gan chip (chay tren MAY CHU).

Thu vien doc QR (theo thu tu uu tien):
  1. zxing-cpp  : nhe, khong phu thuoc numpy, doc tot anh mo/nghieng/QR nho
  2. OpenCV     : du phong neu co cai

zxing-cpp duoc cai vao thu muc vendor/ nam trong code plugin (thu muc duoc mount
tu may that), nen KHONG bi mat khi container LMS duoc tao lai.

Noi dung QR (phan cach bang |):
  so CCCD | so CMND cu | ho ten | ngay sinh (ddmmyyyy) | gioi tinh | dia chi | ngay cap (ddmmyyyy)
"""
import io
import logging
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

log = logging.getLogger(__name__)

VENDOR_DIR = Path(__file__).resolve().parent.parent / "vendor"
if VENDOR_DIR.is_dir() and str(VENDOR_DIR) not in sys.path:
    sys.path.insert(0, str(VENDOR_DIR))

MAX_SIDE = 2000


def _zxing():
    try:
        import zxingcpp  # pylint: disable=import-outside-toplevel
        return zxingcpp
    except ImportError:
        return None


def _opencv():
    try:
        import cv2  # pylint: disable=import-outside-toplevel
        import numpy  # noqa: F401  pylint: disable=import-outside-toplevel,unused-import
        return cv2
    except ImportError:
        return None


def engine_name():
    """Ten thu vien doc QR dang dung (de kiem tra)."""
    if _zxing():
        return "zxing-cpp"
    if _opencv():
        return "opencv"
    return None


def opencv_available():
    """Giu ten cu cho tuong thich: co thu vien doc QR tren may chu hay khong."""
    return engine_name() is not None


def _candidates(img):
    """Ca anh + goc tren ben phai (vi tri QR tren CCCD), phong to 2 lan."""
    w, h = img.size
    yield img
    corner = img.crop((int(w * 0.5), 0, w, int(h * 0.6)))
    yield corner
    yield corner.resize((corner.width * 2, corner.height * 2))


def _read_with_zxing(zx, image_bytes):
    from PIL import Image  # pylint: disable=import-outside-toplevel
    img = Image.open(io.BytesIO(image_bytes)).convert("L")
    if max(img.size) > MAX_SIDE * 2:
        img.thumbnail((MAX_SIDE * 2, MAX_SIDE * 2))
    for cand in _candidates(img):
        for res in zx.read_barcodes(cand):
            if res.text:
                return res.text
    return None


def _read_with_opencv(cv2, image_bytes):
    import numpy as np  # pylint: disable=import-outside-toplevel
    img = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_GRAYSCALE)
    if img is None:
        return None
    h, w = img.shape
    if max(h, w) > MAX_SIDE:
        k = MAX_SIDE / max(h, w)
        img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        h, w = img.shape
    for region in (img, img[0:int(h * 0.6), int(w * 0.5):w]):
        for scale in (1, 2, 3):
            im = region if scale == 1 else cv2.resize(region, None, fx=scale, fy=scale,
                                                       interpolation=cv2.INTER_CUBIC)
            data, _, _ = cv2.QRCodeDetector().detectAndDecode(im)
            if data:
                return data
    return None


def read_qr(image_bytes):
    """Tra ve chuoi trong ma QR, hoac None neu khong doc duoc."""
    zx = _zxing()
    if zx:
        try:
            data = _read_with_zxing(zx, image_bytes)
            if data:
                return data
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC IDV: loi khi doc QR bang zxing-cpp")
    cv2 = _opencv()
    if cv2:
        try:
            return _read_with_opencv(cv2, image_bytes)
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC IDV: loi khi doc QR bang OpenCV")
    if not zx and not cv2:
        log.error("CUSC IDV: chua cai thu vien doc QR (zxing-cpp hoac OpenCV)")
    return None


def _ddmmyyyy(value):
    if not re.fullmatch(r"\d{8}", value or ""):
        return None
    try:
        return date(int(value[4:]), int(value[2:4]), int(value[:2]))
    except ValueError:
        return None


def parse_cccd(data):
    """Tach chuoi QR thanh dict thong tin. Sai dinh dang -> None."""
    parts = [p.strip() for p in (data or "").split("|")]
    if len(parts) < 4 or not re.fullmatch(r"\d{12}", parts[0]):
        return None
    birth = _ddmmyyyy(parts[3])
    if not birth:
        return None
    return {
        "id_number": parts[0],
        "full_name": " ".join(parts[2].split()),
        "date_of_birth": birth,
        "gender": parts[4] if len(parts) > 4 else "",
        "address": parts[5] if len(parts) > 5 else "",
        "issue_date": _ddmmyyyy(parts[6]) if len(parts) > 6 else None,
    }


def norm_name(name):
    """So sanh ho ten: giu dau, khong phan biet hoa thuong, bo khoang trang thua."""
    return " ".join(unicodedata.normalize("NFC", name or "").split()).casefold()
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.13. Tạo file `cusc_idv/phone_countries.py`

**Mục đích:** Danh sách 69 quốc gia và quy tắc kiểm tra số điện thoại, lưu theo chuẩn E.164.

```bash
cat > ~/cusc-idv/cusc_idv/phone_countries.py << 'CUSC_EOF'
"""Danh sach quoc gia cho o So dien thoai (ma vung + do dai so thue bao).

Moi dong: (ma ISO, ten tieng Viet, ma quoc gia, [do dai so thue bao], mau dau so di dong, so vi du)
- "do dai so thue bao" = so chu so SAU ma quoc gia, KHONG tinh so 0 dau.
- "mau dau so di dong" (regex) chi khai bao cho nuoc can kiem tra chat (vd Viet Nam).
So luu vao CSDL theo chuan quoc te E.164: +<ma quoc gia><so thue bao>, vd +84912345678.
"""
import re

COUNTRIES = [
    ("VN", "Việt Nam", "84", [9], r"[35789]\d{8}", "912 345 678"),
    ("LA", "Lào", "856", [8, 9, 10], None, "20 2345 6789"),
    ("KH", "Campuchia", "855", [8, 9], None, "91 234 567"),
    ("TH", "Thái Lan", "66", [9], None, "81 234 5678"),
    ("MM", "Myanmar", "95", [7, 8, 9, 10], None, "9 212 3456"),
    ("MY", "Malaysia", "60", [9, 10], None, "12 345 6789"),
    ("SG", "Singapore", "65", [8], None, "8123 4567"),
    ("ID", "Indonesia", "62", [9, 10, 11, 12], None, "812 345 678"),
    ("PH", "Philippines", "63", [10], None, "905 123 4567"),
    ("BN", "Brunei", "673", [7], None, "712 3456"),
    ("TL", "Đông Timor", "670", [8], None, "7721 2345"),
    ("CN", "Trung Quốc", "86", [11], None, "131 2345 6789"),
    ("TW", "Đài Loan", "886", [9], None, "912 345 678"),
    ("HK", "Hồng Kông", "852", [8], None, "5123 4567"),
    ("MO", "Ma Cao", "853", [8], None, "6612 3456"),
    ("JP", "Nhật Bản", "81", [9, 10], None, "90 1234 5678"),
    ("KR", "Hàn Quốc", "82", [9, 10], None, "10 2345 6789"),
    ("MN", "Mông Cổ", "976", [8], None, "8812 3456"),
    ("IN", "Ấn Độ", "91", [10], None, "81234 56789"),
    ("BD", "Bangladesh", "880", [10], None, "1812 345678"),
    ("PK", "Pakistan", "92", [10], None, "301 2345678"),
    ("LK", "Sri Lanka", "94", [9], None, "71 234 5678"),
    ("NP", "Nepal", "977", [10], None, "984 1234567"),
    ("AE", "Các TVQ Ả Rập Thống nhất", "971", [8, 9], None, "50 123 4567"),
    ("SA", "Ả Rập Xê Út", "966", [9], None, "51 234 5678"),
    ("QA", "Qatar", "974", [8], None, "3312 3456"),
    ("KW", "Kuwait", "965", [8], None, "500 12345"),
    ("IL", "Israel", "972", [8, 9], None, "50 234 5678"),
    ("TR", "Thổ Nhĩ Kỳ", "90", [10], None, "501 234 5678"),
    ("US", "Hoa Kỳ", "1", [10], None, "201 555 0123"),
    ("CA", "Canada", "1", [10], None, "506 234 5678"),
    ("MX", "Mexico", "52", [10], None, "222 123 4567"),
    ("BR", "Brazil", "55", [10, 11], None, "11 96123 4567"),
    ("AR", "Argentina", "54", [10, 11], None, "11 2345 6789"),
    ("CL", "Chile", "56", [9], None, "2 2123 4567"),
    ("CO", "Colombia", "57", [10], None, "321 1234567"),
    ("PE", "Peru", "51", [9], None, "912 345 678"),
    ("CU", "Cuba", "53", [8], None, "5 1234567"),
    ("GB", "Vương quốc Anh", "44", [10], None, "7400 123456"),
    ("IE", "Ireland", "353", [9], None, "85 012 3456"),
    ("FR", "Pháp", "33", [9], None, "6 12 34 56 78"),
    ("DE", "Đức", "49", [10, 11], None, "1512 3456789"),
    ("IT", "Ý", "39", [9, 10], None, "312 345 6789"),
    ("ES", "Tây Ban Nha", "34", [9], None, "612 34 56 78"),
    ("PT", "Bồ Đào Nha", "351", [9], None, "912 345 678"),
    ("NL", "Hà Lan", "31", [9], None, "6 12345678"),
    ("BE", "Bỉ", "32", [8, 9], None, "470 12 34 56"),
    ("CH", "Thụy Sĩ", "41", [9], None, "78 123 45 67"),
    ("AT", "Áo", "43", [10, 11, 12, 13], None, "664 123456"),
    ("SE", "Thụy Điển", "46", [7, 8, 9], None, "70 123 45 67"),
    ("NO", "Na Uy", "47", [8], None, "406 12 345"),
    ("DK", "Đan Mạch", "45", [8], None, "32 12 34 56"),
    ("FI", "Phần Lan", "358", [9, 10], None, "41 2345678"),
    ("PL", "Ba Lan", "48", [9], None, "512 345 678"),
    ("CZ", "Séc", "420", [9], None, "601 123 456"),
    ("HU", "Hungary", "36", [9], None, "20 123 4567"),
    ("RO", "Romania", "40", [9], None, "712 034 567"),
    ("GR", "Hy Lạp", "30", [10], None, "691 234 5678"),
    ("RU", "Nga", "7", [10], None, "912 345 67 89"),
    ("UA", "Ukraina", "380", [9], None, "50 123 4567"),
    ("BY", "Belarus", "375", [9], None, "29 491 1911"),
    ("KZ", "Kazakhstan", "7", [10], None, "771 000 9998"),
    ("AU", "Úc", "61", [9], None, "412 345 678"),
    ("NZ", "New Zealand", "64", [8, 9, 10], None, "21 123 4567"),
    ("EG", "Ai Cập", "20", [10], None, "100 123 4567"),
    ("ZA", "Nam Phi", "27", [9], None, "71 123 4567"),
    ("NG", "Nigeria", "234", [10], None, "802 123 4567"),
    ("KE", "Kenya", "254", [9], None, "712 123456"),
    ("MA", "Ma Rốc", "212", [9], None, "650 123456"),
]

BY_ISO = {c[0]: c for c in COUNTRIES}


def for_template():
    """Du lieu dua sang trang (json_script)."""
    return [{"iso": iso, "name": name, "dial": dial, "len": lens, "mobile": pat or "", "ex": ex}
            for iso, name, dial, lens, pat, ex in COUNTRIES]


def normalize(raw, iso=""):
    """Tra ve (so_E164, loi). raw co the la '+84912345678' hoac '0912 345 678' (kem iso)."""
    s = re.sub(r"[\s.\-()]", "", raw or "")
    if s.startswith("00"):
        s = "+" + s[2:]
    if not s:
        return "", "Vui lòng nhập số điện thoại."
    if not re.fullmatch(r"\+?\d+", s):
        return "", "Số điện thoại chỉ gồm chữ số."
    if s.startswith("+"):
        digits = s[1:]
        c = BY_ISO.get(iso.upper()) if iso else None
        if c and not digits.startswith(c[2]):
            c = None
        if not c:  # tu nhan dien theo ma quoc gia dai nhat
            for cand in sorted(COUNTRIES, key=lambda x: -len(x[2])):
                if digits.startswith(cand[2]):
                    c = cand
                    break
        if not c:
            return "", "Mã quốc gia không được hỗ trợ."
        nsn = digits[len(c[2]):]
    else:
        c = BY_ISO.get((iso or "VN").upper())
        if not c:
            return "", "Vui lòng chọn quốc gia."
        nsn = s
    iso_, name, dial, lens, pat, ex = c
    if nsn.startswith("0") and iso_ != "IT":  # bo so 0 dau (vd 0912... -> 912...)
        nsn = nsn[1:]
    if len(nsn) not in lens or (pat and not re.fullmatch(pat, nsn)):
        if iso_ == "VN":
            return "", "Số điện thoại Việt Nam không hợp lệ. Nhập 10 số, ví dụ 0912345678."
        return "", "Số điện thoại %s không hợp lệ (ví dụ: +%s %s)." % (name, dial, ex)
    return "+" + dial + nsn, ""


def display(e164):
    """'+84912345678' -> '+84 912345678 (Việt Nam)' de hien thi cho giao vu."""
    if not e164 or not e164.startswith("+"):
        return e164 or ""
    digits = e164[1:]
    for c in sorted(COUNTRIES, key=lambda x: -len(x[2])):
        if digits.startswith(c[2]):
            return "+%s %s" % (c[2], digits[len(c[2]):])
    return e164
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.14. Tạo file `cusc_idv/rules.py`

**Mục đích:** Ràng buộc: 1 tài khoản – 1 CCCD, 1 CCCD – 1 tài khoản, đủ 16 tuổi.

```bash
cat > ~/cusc-idv/cusc_idv/rules.py << 'CUSC_EOF'
"""Cac rang buoc nghiep vu cua xac thuc danh tinh.

- Mot tai khoan chi duoc xac thuc bang MOT so CCCD.
- Mot so CCCD chi duoc dung cho MOT tai khoan.
- Hoc vien phai du tuoi toi thieu (mac dinh 16, theo Nghi dinh 13/2023 ve du lieu tre em).
"""
from datetime import date

from django.conf import settings

from .models import IdentitySubmission


class CccdBindingError(Exception):
    """Vi pham rang buoc nghiep vu."""


def check_cccd_binding(user, id_number):
    """Tra ve thong bao loi (chuoi) neu vi pham, None neu hop le."""
    own = (IdentitySubmission.objects
           .filter(user=user, status=IdentitySubmission.STATUS_APPROVED)
           .exclude(id_number=id_number)
           .first())
    if own:
        return (f"Tài khoản của bạn đã được xác thực với CCCD {own.masked_id()}. "
                "Không thể xác thực bằng một CCCD khác.")

    used = (IdentitySubmission.objects
            .filter(id_number=id_number,
                    status__in=[IdentitySubmission.STATUS_PENDING, IdentitySubmission.STATUS_APPROVED])
            .exclude(user=user)
            .exists())
    if used:
        return ("Số CCCD này đã được dùng để xác thực cho một tài khoản khác. "
                "Nếu đây là CCCD của bạn, vui lòng liên hệ CUSC để được hỗ trợ.")
    return None


def age_on(birth, today=None):
    today = today or date.today()
    return today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))


def check_age(birth):
    min_age = getattr(settings, "CUSC_IDV_MIN_AGE", 16)
    if birth and age_on(birth) < min_age:
        return (f"Học viên dưới {min_age} tuổi cần có sự đồng ý của cha mẹ hoặc người giám hộ. "
                "Vui lòng liên hệ CUSC để được hỗ trợ.")
    return None


def ensure_can_approve(submission):
    """Kiem tra lan cuoi truoc khi duyet."""
    msg = check_cccd_binding(submission.user, submission.id_number) or check_age(submission.date_of_birth)
    if msg:
        raise CccdBindingError(msg)
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.15. Tạo file `cusc_idv/permissions.py`

**Mục đích:** Ai được duyệt hồ sơ: Quản trị hệ thống (superuser) và nhóm Giáo vụ.

```bash
cat > ~/cusc-idv/cusc_idv/permissions.py << 'CUSC_EOF'
"""Ai duoc duyet ho so CCCD: Quan tri he thong (superuser) va nhom Giao vu."""
from django.conf import settings


def reviewer_group_name():
    return getattr(settings, "CUSC_IDV_REVIEWER_GROUP", "Giáo vụ")


def is_reviewer(user):
    if not (user and user.is_authenticated and user.is_active):
        return False
    return user.is_superuser or user.groups.filter(name=reviewer_group_name()).exists()
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.16. Tạo file `cusc_idv/signals.py`

**Mục đích:** Khóa họ tên sau khi xác minh (họ tên in trên chứng chỉ luôn là họ tên trên CCCD); nối tín hiệu cấp chứng chỉ với email chúc mừng.

```bash
cat > ~/cusc-idv/cusc_idv/signals.py << 'CUSC_EOF'
"""Khoa ho ten sau khi xac minh: ho ten in tren chung chi luon la ho ten tren CCCD."""
import logging

from django.db.models.signals import pre_save

log = logging.getLogger(__name__)


def lock_verified_name(sender, instance, **kwargs):  # pylint: disable=unused-argument
    if not instance.pk:
        return
    from .models import IdentitySubmission  # pylint: disable=import-outside-toplevel
    approved = (IdentitySubmission.objects
                .filter(user_id=instance.user_id, status=IdentitySubmission.STATUS_APPROVED)
                .order_by("-reviewed_at")
                .first())
    if approved and instance.name != approved.full_name:
        log.info("CUSC IDV: giu nguyen ho ten da xac minh cho user %s (bo qua '%s')",
                 instance.user_id, instance.name)
        instance.name = approved.full_name


def connect():
    try:
        from common.djangoapps.student.models import UserProfile  # pylint: disable=import-outside-toplevel
    except ImportError:
        return
    pre_save.connect(lock_verified_name, sender=UserProfile, dispatch_uid="cusc_idv_lock_verified_name")

    # 0.6.0: chuc mung khi nhan chung chi (email 1 lan)
    try:
        from openedx.core.djangoapps.signals.signals import COURSE_CERT_AWARDED  # pylint: disable=import-outside-toplevel
        from .congrats import on_cert_awarded  # pylint: disable=import-outside-toplevel
        COURSE_CERT_AWARDED.connect(on_cert_awarded, dispatch_uid="cusc_idv_congrats_email")
    except ImportError:
        log.warning("CUSC IDV: khong tim thay COURSE_CERT_AWARDED, tat email chuc mung")
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.17. Tạo file `cusc_idv/serializers.py`

**Mục đích:** Kiểm tra dữ liệu học viên gửi lên (họ tên, CCCD, ngày sinh, số điện thoại, ảnh); thu nhỏ ảnh trước khi lưu.

```bash
cat > ~/cusc-idv/cusc_idv/serializers.py << 'CUSC_EOF'
import re
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageOps
from rest_framework import serializers

from . import qr
from .models import IdentitySubmission
from .rules import check_age, check_cccd_binding
from .utils import vn_date, vn_datetime

ALLOWED_FORMATS = {"JPEG", "MPO", "PNG", "WEBP"}
MIN_SIDE = 300            # anh qua nho thi khong doc duoc CCCD
MAX_PIXELS = 25_000_000   # chan anh "bom" giai nen (~25 megapixel)

QR_UNREADABLE = ("Không đọc được mã QR trên mặt trước CCCD. Hãy chụp rõ nét, đủ sáng, "
                 "không lóa, thấy rõ mã QR ở góc trên bên phải thẻ.")
QR_INVALID = "Mã QR trên ảnh không phải mã QR của CCCD."


def shrink_image(cf):
    """Thu nho anh truoc khi luu: canh dai nhat <= CUSC_IDV_STORE_MAX_SIDE (mac dinh 2000px), JPG chat luong 85."""
    side = int(getattr(settings, "CUSC_IDV_STORE_MAX_SIDE", 2000) or 0)
    cf.seek(0)
    img = Image.open(cf)
    img.load()
    if side and max(img.size) > side:
        img.thumbnail((side, side), getattr(Image, "Resampling", Image).LANCZOS)
    out = BytesIO()
    img.convert("RGB").save(out, format="JPEG", quality=85, optimize=True)
    return ContentFile(out.getvalue(), name="image.jpg")


def clean_image(f, shrink=True):
    """Kiem tra file la anh that, xoay dung chieu, xoa EXIF/GPS, luu lai thanh JPG sach.

    shrink=False: giu do phan giai goc (de doc ma QR tren mat truoc), thu nho sau khi doc xong.
    """
    max_mb = settings.CUSC_IDV_MAX_UPLOAD_MB
    if f.size > max_mb * 1024 * 1024:
        raise serializers.ValidationError(f"Ảnh tối đa {max_mb}MB.")
    try:
        probe = Image.open(f)
        probe.verify()           # file doi duoi thanh .jpg se loi o day
        f.seek(0)
        img = Image.open(f)
        img.load()
    except Exception:  # pylint: disable=broad-except
        raise serializers.ValidationError("File không phải ảnh hợp lệ.")  # pylint: disable=raise-missing-from

    if img.format not in ALLOWED_FORMATS:
        raise serializers.ValidationError("Chỉ chấp nhận ảnh JPG, PNG hoặc WEBP.")
    if img.width * img.height > MAX_PIXELS:
        raise serializers.ValidationError("Ảnh có độ phân giải quá lớn.")
    if min(img.size) < MIN_SIDE:
        raise serializers.ValidationError("Ảnh quá nhỏ hoặc mờ, vui lòng chụp rõ hơn.")

    img = ImageOps.exif_transpose(img).convert("RGB")
    out = BytesIO()
    img.save(out, format="JPEG", quality=92)
    cf = ContentFile(out.getvalue(), name="image.jpg")
    return shrink_image(cf) if shrink else cf


def read_cccd_from_file(f):
    """Doc chuoi QR tu file anh (da qua clean_image)."""
    f.seek(0)
    data = qr.read_qr(f.read())
    f.seek(0)
    return data


class SubmissionCreateSerializer(serializers.ModelSerializer):
    """Hoc vien CHI gui duoc cac truong nay - khong co trang thai."""

    class Meta:
        model = IdentitySubmission
        fields = ["full_name", "id_number", "date_of_birth", "phone_number", "id_front", "id_back", "portrait"]
        extra_kwargs = {"phone_number": {"required": True, "allow_blank": False, "max_length": 30, "error_messages": {
            "required": "Vui lòng nhập số điện thoại.", "blank": "Vui lòng nhập số điện thoại."}}}

    def validate_phone_number(self, value):
        """So di dong nhieu quoc gia. Luu theo chuan E.164, vd +84912345678."""
        from .phone_countries import normalize
        phone, err = normalize(value, "VN")
        if err:
            raise serializers.ValidationError(err)
        return phone

    def validate_full_name(self, value):
        value = " ".join(value.split())
        if len(value) < 3:
            raise serializers.ValidationError("Họ tên không hợp lệ.")
        return value

    def validate_id_number(self, value):
        if not re.fullmatch(r"\d{12}", value or ""):
            raise serializers.ValidationError("Số CCCD phải gồm đúng 12 chữ số.")
        return value

    def validate_id_front(self, value):
        return clean_image(value, shrink=False)   # doc QR o do phan giai goc, thu nho trong validate()

    def validate_id_back(self, value):
        return clean_image(value)

    def validate_portrait(self, value):
        return clean_image(value)

    def validate(self, attrs):
        attrs = self._validate_qr(attrs)
        attrs["id_front"] = shrink_image(attrs["id_front"])   # doc QR xong moi thu nho de luu
        return attrs

    def _validate_qr(self, attrs):
        """May chu tu doc QR tren anh mat truoc, doi chieu thong tin. Sai -> khong cho nop."""
        raw = read_cccd_from_file(attrs["id_front"])
        if not raw:
            if settings.CUSC_IDV_REQUIRE_QR:
                raise serializers.ValidationError({"id_front": QR_UNREADABLE})
            self._check_rules(attrs["id_number"], attrs["date_of_birth"])
            return attrs   # tat bat buoc QR -> de nguoi duyet doi chieu tay

        info = qr.parse_cccd(raw)
        if not info:
            raise serializers.ValidationError({"id_front": QR_INVALID})

        errors = {}
        if info["id_number"] != attrs["id_number"]:
            errors["id_number"] = "Số CCCD không khớp với thẻ."
        if qr.norm_name(info["full_name"]) != qr.norm_name(attrs["full_name"]):
            errors["full_name"] = "Họ tên không khớp với thẻ CCCD."
        if info["date_of_birth"] != attrs["date_of_birth"]:
            errors["date_of_birth"] = "Ngày sinh không khớp với thẻ CCCD."
        if errors:
            raise serializers.ValidationError(errors)

        self._check_rules(attrs["id_number"], attrs["date_of_birth"])
        attrs["full_name"] = info["full_name"]   # dung dung ho ten in tren the
        return attrs

    def _check_rules(self, id_number, birth):
        """1 tai khoan - 1 CCCD, 1 CCCD - 1 tai khoan, du tuoi."""
        msg = check_age(birth)
        if msg:
            raise serializers.ValidationError({"date_of_birth": msg})
        request = self.context.get("request")
        if request is not None:
            msg = check_cccd_binding(request.user, id_number)
            if msg:
                raise serializers.ValidationError({"id_number": msg})


class SubmissionStatusSerializer(serializers.ModelSerializer):
    """Hoc vien CHI XEM trang thai - tat ca truong deu read-only."""
    id_number = serializers.CharField(source="masked_id", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    date_of_birth = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()
    reviewed_at = serializers.SerializerMethodField()
    ma_ho_so = serializers.CharField(read_only=True)
    anh = serializers.SerializerMethodField()

    class Meta:
        model = IdentitySubmission
        fields = [
            "id", "ma_ho_so", "anh", "full_name", "id_number", "date_of_birth", "status", "status_display",
            "reject_reason", "created_at", "reviewed_at",
        ]
        read_only_fields = fields

    def get_date_of_birth(self, obj):
        return vn_date(obj.date_of_birth)

    def get_anh(self, obj):
        """Duong dan 3 anh (xem qua /api/cusc-idv/v1/image/..., co kiem tra quyen)."""
        from django.urls import reverse  # pylint: disable=import-outside-toplevel
        return {f: reverse("cusc_idv:image", args=[obj.pk, f])
                for f in ("id_front", "id_back", "portrait") if getattr(obj, f)}

    def get_created_at(self, obj):
        return vn_datetime(obj.created_at)

    def get_reviewed_at(self, obj):
        return vn_datetime(obj.reviewed_at)
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.18. Tạo file `cusc_idv/services.py`

**Mục đích:** Duyệt / Từ chối: ghi ManualVerification (hiệu lực 100 năm), cập nhật họ tên, **tự cấp chứng chỉ** cho các khóa đã đạt.

```bash
cat > ~/cusc-idv/cusc_idv/services.py << 'CUSC_EOF'
import logging
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import IdentitySubmission
from .rules import CccdBindingError, ensure_can_approve  # noqa: F401

log = logging.getLogger(__name__)


def approve(submission, reviewer):
    from common.djangoapps.student.models import CourseEnrollment
    from lms.djangoapps.certificates.generation_handler import generate_certificate_task
    from lms.djangoapps.verify_student.models import ManualVerification

    ensure_can_approve(submission)   # 1 tai khoan - 1 CCCD, 1 CCCD - 1 tai khoan, du tuoi
    user = submission.user
    with transaction.atomic():
        submission.status = IdentitySubmission.STATUS_APPROVED
        submission.reviewed_by = reviewer
        submission.reviewed_at = timezone.now()
        submission.reject_reason = ""
        submission.save()

        # Danh dau "da xac minh" theo co che chinh thuc cua Open edX
        # Xac thuc 1 lan dung cho moi khoa ve sau (CUSC_IDV_VALID_DAYS, mac dinh ~100 nam)
        ManualVerification.objects.create(
            user=user,
            status="approved",
            name=submission.full_name,
            reason=f"CUSC IDV #{submission.pk} - CCCD {submission.masked_id()}",
            expiration_date=timezone.now() + timedelta(days=settings.CUSC_IDV_VALID_DAYS),
        )

        # Ho ten (doc tu QR tren the) se in len chung chi
        profile = user.profile
        profile.name = submission.full_name
        profile.save()

    # Thu cap chung chi cho cac khoa da dat (khoa chua dat se tu bo qua)
    for enrollment in CourseEnrollment.enrollments_for_user(user):
        try:
            generate_certificate_task(user, enrollment.course_id)
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC IDV: loi khi cap chung chi %s cho %s", enrollment.course_id, user.username)


def reject(submission, reviewer, reason):
    submission.status = IdentitySubmission.STATUS_REJECTED
    submission.reviewed_by = reviewer
    submission.reviewed_at = timezone.now()
    submission.reject_reason = reason
    submission.save()
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.19. Tạo file `cusc_idv/congrats.py`

**Mục đích:** Email chúc mừng khi nhận chứng chỉ (gửi 1 lần) + ghi nhận lần đầu xem màn hình chúc mừng.

```bash
cat > ~/cusc-idv/cusc_idv/congrats.py << 'CUSC_EOF'
"""Chuc mung hoc vien khi nhan chung chi.

- Email chuc mung: gui 1 lan cho moi (hoc vien, khoa hoc), ngay khi chung chi chuyen sang "downloadable"
  (bat ky cach cap nao: bam nut, Giao vu duyet, tu dong khi dat diem...).
- Man hinh chuc mung (phao giay): hien lan dau hoc vien mo trang Cap chung chi sau khi duoc cap.
Bang ghi nhan: cusc_idv_certificatecongrats (de khong gui trung).
"""
import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db import transaction
from django.utils import timezone
from django.utils.html import escape

log = logging.getLogger(__name__)


def _record(user, course_key):
    from .models import CertificateCongrats  # pylint: disable=import-outside-toplevel
    obj, _ = CertificateCongrats.objects.get_or_create(user=user, course_id=str(course_key))
    return obj


def mark_seen(user, course_key):
    """Tra ve True neu day la LAN DAU hoc vien xem man hinh chuc mung cua khoa nay."""
    from .models import CertificateCongrats  # pylint: disable=import-outside-toplevel
    try:
        rec = _record(user, course_key)
        return bool(CertificateCongrats.objects.filter(pk=rec.pk, seen_at__isnull=True)
                    .update(seen_at=timezone.now()))
    except Exception:  # pylint: disable=broad-except
        log.exception("CUSC IDV: khong ghi nhan duoc man hinh chuc mung %s %s", user, course_key)
        return False


def cert_info(user, course_key):
    """Ho ten (theo CCCD), ten khoa hoc, link chung chi."""
    from opaque_keys.edx.keys import CourseKey  # pylint: disable=import-outside-toplevel
    from lms.djangoapps.certificates.models import GeneratedCertificate  # pylint: disable=import-outside-toplevel
    from openedx.core.djangoapps.content.course_overviews.models import CourseOverview  # pylint: disable=import-outside-toplevel
    from .models import IdentitySubmission  # pylint: disable=import-outside-toplevel

    key = CourseKey.from_string(str(course_key))
    try:
        course_name = CourseOverview.get_from_id(key).display_name
    except Exception:  # pylint: disable=broad-except
        course_name = str(key)
    approved = (IdentitySubmission.objects.filter(user=user, status=IdentitySubmission.STATUS_APPROVED)
                .order_by("-reviewed_at").first())
    name = (approved.full_name if approved else "") or getattr(getattr(user, "profile", None), "name", "") \
        or user.username
    cert = GeneratedCertificate.certificate_for_student(user, key)
    lms = str(getattr(settings, "LMS_ROOT_URL", "")).rstrip("/")
    url = f"{lms}/certificates/{cert.verify_uuid}" if cert and cert.verify_uuid else ""
    return {"name": name, "course_name": course_name, "url": url}


def build_email(info):
    org = settings.CUSC_IDV_ORG_NAME
    platform = getattr(settings, "PLATFORM_NAME", "Open edX")
    subject = f"🎉 Chúc mừng bạn đã nhận chứng chỉ: {info['course_name']}"
    text = (
        f"Chào {info['name']},\n\n"
        f"Chúc mừng bạn đã hoàn thành khóa học \"{info['course_name']}\" và được cấp chứng chỉ trên {platform}.\n\n"
        f"Xem chứng chỉ: {info['url']}\n\n"
        "Chứng chỉ ghi họ tên đã xác thực theo CCCD và có mã QR để kiểm tra tính xác thực.\n"
        "Chúc bạn tiếp tục gặt hái nhiều thành công!\n\n"
        f"Trân trọng,\n{org}\n"
    )
    e = {k: escape(v) for k, v in info.items()}
    button = (f'<p style="margin:26px 0"><a href="{e["url"]}" style="background:#9D0054;color:#ffffff;'
              'padding:13px 26px;border-radius:10px;text-decoration:none;font-weight:600;display:inline-block">'
              'Xem chứng chỉ</a></p>') if info["url"] else ""
    html = f"""<!DOCTYPE html><html lang="vi"><body style="margin:0;background:#f4f6f9;font-family:Arial,Helvetica,sans-serif;color:#1f2933">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f6f9;padding:28px 12px"><tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-radius:14px;overflow:hidden;border:1px solid #e3e7ee">
<tr><td style="background:linear-gradient(90deg,#0d4f9e,#14b37d);background-color:#0d4f9e;padding:30px 28px;color:#ffffff;text-align:center">
<div style="font-size:44px;line-height:1">🎓</div>
<h1 style="margin:12px 0 0;font-size:24px">Chúc mừng {e['name']}!</h1></td></tr>
<tr><td style="padding:28px;font-size:15px;line-height:1.6;text-align:center">
<p style="margin:0 0 10px">Bạn đã hoàn thành khóa học</p>
<p style="margin:0 0 14px;font-size:19px;font-weight:700;color:#0A3055">{e['course_name']}</p>
<p style="margin:0">và được cấp chứng chỉ trên {escape(platform)}.</p>
{button}
<p style="margin:0;color:#6b7280;font-size:13px">Chứng chỉ ghi họ tên đã xác thực theo CCCD và có mã QR để kiểm tra tính xác thực.</p>
</td></tr>
<tr><td style="padding:18px 28px;border-top:1px solid #e3e7ee;color:#6b7280;font-size:13px;text-align:center">
Chúc bạn tiếp tục gặt hái nhiều thành công!<br>{escape(org)}</td></tr>
</table></td></tr></table></body></html>"""
    return subject, text, html


def send_congrats_email(rec_id):
    from .models import CertificateCongrats  # pylint: disable=import-outside-toplevel
    # Chi 1 tien trinh "chiem" duoc ban ghi -> khong gui trung
    if not CertificateCongrats.objects.filter(pk=rec_id, emailed_at__isnull=True).update(emailed_at=timezone.now()):
        return
    rec = CertificateCongrats.objects.select_related("user").get(pk=rec_id)
    user = rec.user
    if not user.email:
        return
    try:
        info = cert_info(user, rec.course_id)
        subject, text, html = build_email(info)
        msg = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [user.email])
        msg.attach_alternative(html, "text/html")
        msg.send()
        log.info("CUSC IDV: da gui email chuc mung chung chi %s cho %s", rec.course_id, user.username)
    except Exception:  # pylint: disable=broad-except
        CertificateCongrats.objects.filter(pk=rec_id).update(emailed_at=None)   # lan sau gui lai
        log.exception("CUSC IDV: KHONG gui duoc email chuc mung %s cho %s", rec.course_id, user.username)


def on_cert_awarded(sender, user=None, course_key=None, status=None, **kwargs):  # pylint: disable=unused-argument
    """Nhan tin hieu COURSE_CERT_AWARDED cua Open edX (chung chi da cap)."""
    if user is None or course_key is None or status != "downloadable":
        return
    if not getattr(settings, "CUSC_IDV_CONGRATS_EMAIL", True):
        return
    try:
        rec = _record(user, course_key)
    except Exception:  # pylint: disable=broad-except
        log.exception("CUSC IDV: khong ghi nhan duoc chung chi %s cua %s", course_key, user)
        return
    if rec.emailed_at:
        return
    transaction.on_commit(lambda: send_congrats_email(rec.pk))
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.20. Tạo file `cusc_idv/ui.py`

**Mục đích:** Logo, tên hệ thống, đường dẫn các MFE cho đầu trang chung.

```bash
cat > ~/cusc-idv/cusc_idv/ui.py << 'CUSC_EOF'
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
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.21. Tạo file `cusc_idv/views.py`

**Mục đích:** Trang xác thực của học viên và các API: trạng thái, quét QR, gửi hồ sơ, xem ảnh.

```bash
cat > ~/cusc-idv/cusc_idv/views.py << 'CUSC_EOF'
import logging
import mimetypes
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from edx_rest_framework_extensions.auth.jwt.authentication import JwtAuthentication
from edx_rest_framework_extensions.auth.session.authentication import (
    SessionAuthenticationAllowInactiveUser,
)
from rest_framework import generics, permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from . import qr
from .models import IdentitySubmission
from .phone_countries import for_template as phone_countries
from .permissions import is_reviewer
from .rules import check_age, check_cccd_binding
from .serializers import (
    QR_INVALID, QR_UNREADABLE, SubmissionCreateSerializer, SubmissionStatusSerializer,
    clean_image, read_cccd_from_file,
)
from .ui import site_context
from .utils import vn_date

log = logging.getLogger(__name__)

AUTH_CLASSES = [JwtAuthentication, SessionAuthenticationAllowInactiveUser]
RENDERERS = [JSONRenderer]   # khong co trang test cua Django


def _is_verified(user):
    from lms.djangoapps.verify_student.services import IDVerificationService
    return IDVerificationService.user_is_verified(user)


def _course_list(user):
    from common.djangoapps.student.models import CourseEnrollment
    from lms.djangoapps.certificates.api import get_certificate_url
    from lms.djangoapps.certificates.models import GeneratedCertificate
    from lms.djangoapps.grades.api import CourseGradeFactory

    items = []
    for enrollment in CourseEnrollment.enrollments_for_user(user):
        key = enrollment.course_id
        item = {
            "course_id": str(key), "course_name": str(key), "mode": enrollment.mode,
            "passed": False, "percent": 0, "certificate_status": None, "certificate_url": None,
        }
        try:
            item["course_name"] = enrollment.course_overview.display_name
        except Exception:  # pylint: disable=broad-except
            pass
        try:
            grade = CourseGradeFactory().read(user, course_key=key)
            item["passed"] = bool(grade.passed)
            item["percent"] = round((grade.percent or 0) * 100)
        except Exception:  # pylint: disable=broad-except
            log.exception("CUSC IDV: khong doc duoc diem %s", key)
        cert = GeneratedCertificate.certificate_for_student(user, key)
        if cert:
            item["certificate_status"] = cert.status
            if cert.status == "downloadable":
                try:
                    item["certificate_url"] = get_certificate_url(
                        user_id=user.id, course_id=key, uuid=cert.verify_uuid)
                except Exception:  # pylint: disable=broad-except
                    pass
        items.append(item)
    return items


class StatusView(APIView):
    """GET: trang thai xac minh + ho so moi nhat + danh sach khoa hoc."""
    authentication_classes = AUTH_CLASSES
    permission_classes = [permissions.IsAuthenticated]
    renderer_classes = RENDERERS

    def get(self, request):
        user = request.user
        latest = IdentitySubmission.objects.filter(user=user).first()
        return Response({
            "username": user.username,
            "verified": _is_verified(user),
            "submission": SubmissionStatusSerializer(latest).data if latest else None,
            "courses": _course_list(user),
        })


class ScanQrView(APIView):
    """POST multipart (image): doc ma QR tren mat truoc CCCD, tra ve thong tin de dien san vao form."""
    authentication_classes = AUTH_CLASSES
    permission_classes = [permissions.IsAuthenticated]
    renderer_classes = RENDERERS
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        upload = request.FILES.get("image")
        if not upload:
            return Response({"detail": "Chưa có ảnh mặt trước CCCD."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            image = clean_image(upload, shrink=False)
        except ValidationError as exc:
            return Response({"detail": " ".join(str(m) for m in exc.detail)},
                            status=status.HTTP_400_BAD_REQUEST)

        data = read_cccd_from_file(image)
        if not data:
            return Response({"detail": QR_UNREADABLE, "code": "unreadable"},
                            status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        info = qr.parse_cccd(data)
        if not info:
            return Response({"detail": QR_INVALID, "code": "invalid"},
                            status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        msg = check_age(info["date_of_birth"]) or check_cccd_binding(request.user, info["id_number"])
        if msg:
            return Response({"detail": msg, "code": "rule"}, status=status.HTTP_409_CONFLICT)

        return Response({
            "id_number": info["id_number"],
            "full_name": info["full_name"],
            "date_of_birth": info["date_of_birth"].isoformat(),     # gui len lai khi nop
            "date_of_birth_display": vn_date(info["date_of_birth"]),
            "gender": info["gender"],
        })


class SubmitView(generics.CreateAPIView):
    """POST multipart: gui ho so CCCD."""
    authentication_classes = AUTH_CLASSES
    permission_classes = [permissions.IsAuthenticated]
    renderer_classes = RENDERERS
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = SubmissionCreateSerializer

    def create(self, request, *args, **kwargs):
        user = request.user
        if _is_verified(user):
            return Response({"detail": "Tài khoản đã được xác minh danh tính."},
                            status=status.HTTP_400_BAD_REQUEST)
        if IdentitySubmission.objects.filter(
            user=user, status=IdentitySubmission.STATUS_PENDING
        ).exists():
            return Response({"detail": "Hồ sơ của bạn đang chờ duyệt."},
                            status=status.HTTP_400_BAD_REQUEST)

        # Gioi han so lan gui trong 24 gio
        limit = settings.CUSC_IDV_MAX_SUBMISSIONS_PER_DAY
        since = timezone.now() - timedelta(hours=24)
        if IdentitySubmission.objects.filter(user=user, created_at__gte=since).count() >= limit:
            return Response(
                {"detail": f"Bạn đã gửi {limit} lần trong 24 giờ qua. Vui lòng thử lại sau."},
                status=status.HTTP_429_TOO_MANY_REQUESTS)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        submission = serializer.save(user=user)
        return Response(dict(SubmissionStatusSerializer(submission).data),
                        status=status.HTTP_201_CREATED)


ALLOWED_FIELDS = {"id_front", "id_back", "portrait"}


@login_required
def image_view(request, pk, field):
    """Anh CCCD: chi nguoi duyet (Quan tri he thong, Giao vu) va CHINH hoc vien cua ho so xem duoc."""
    if field not in ALLOWED_FIELDS:
        raise Http404
    submission = IdentitySubmission.objects.filter(pk=pk).first()
    reviewer = is_reviewer(request.user)
    if submission is None or not (reviewer or submission.user_id == request.user.id):
        if reviewer:
            raise Http404
        return HttpResponseForbidden("Bạn không có quyền xem ảnh CCCD.")   # khong tiet lo ho so co ton tai
    file_field = getattr(submission, field)
    if not file_field:
        raise Http404
    content_type = mimetypes.guess_type(file_field.name)[0] or "application/octet-stream"
    resp = FileResponse(file_field.open("rb"), content_type=content_type)
    resp["Cache-Control"] = "no-store, private, max-age=0"   # may dung chung: khong luu anh lai
    resp["X-Content-Type-Options"] = "nosniff"
    return resp


@login_required
def verify_page(request):
    """Trang xac thuc danh tinh cho hoc vien."""
    ctx = site_context(request)
    ctx.update({
        "username": request.user.username,
        "require_qr": settings.CUSC_IDV_REQUIRE_QR,
        "phone_countries": phone_countries(),
    })
    return render(request, "cusc_idv/verify.html", ctx)
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.22. Tạo file `cusc_idv/views_review.py`

**Mục đích:** Trang duyệt hồ sơ của Giáo vụ (danh sách và chi tiết).

```bash
cat > ~/cusc-idv/cusc_idv/views_review.py << 'CUSC_EOF'
"""Trang duyet ho so CCCD rieng (tach khoi LMS Administration).

Chi Quan tri he thong (superuser) va thanh vien nhom "Giao vu" moi vao duoc.
"""
import re
from functools import wraps

from django.contrib import messages
from django.contrib.messages import get_messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from . import services
from .models import IdentitySubmission
from .permissions import is_reviewer
from .rules import age_on, check_age, check_cccd_binding
from .ui import site_context
from .utils import vn_date, vn_datetime

S = IdentitySubmission
TABS = [
    (S.STATUS_PENDING, "Chờ duyệt"),
    (S.STATUS_APPROVED, "Đã duyệt"),
    (S.STATUS_REJECTED, "Từ chối"),
    ("all", "Tất cả"),
]


def reviewer_required(view):
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not is_reviewer(request.user):
            return HttpResponseForbidden(
                "Bạn không có quyền duyệt hồ sơ CCCD. Chỉ Quản trị hệ thống và Giáo vụ được truy cập.")
        return view(request, *args, **kwargs)
    return wrapper


def _row(sub):
    return {
        "obj": sub,
        "masked": sub.masked_id(),
        "created": vn_datetime(sub.created_at),
        "reviewed": vn_datetime(sub.reviewed_at) or "",
        "reviewer": sub.reviewed_by.username if sub.reviewed_by else "",
    }


@reviewer_required
def review_list(request):
    tab = request.GET.get("tt", S.STATUS_PENDING)
    q = (request.GET.get("q") or "").strip()

    qs = S.objects.select_related("user", "reviewed_by").order_by("-created_at")
    if tab != "all":
        qs = qs.filter(status=tab)
    if q:
        # Ma ho so: "HS-000016", "HS000016", "hs16" ; ma tai khoan: "u000092"
        m_hs = re.fullmatch(r"(?i)hs-?0*(\d+)", q.replace(" ", ""))
        m_u = re.fullmatch(r"(?i)u0*(\d+)(_.*)?", q.replace(" ", ""))
        tat_ca = S.objects.select_related("user", "reviewed_by").order_by("-created_at")   # tim theo ma: moi trang thai
        if m_hs:
            qs = tat_ca.filter(pk=int(m_hs.group(1)))
        elif m_u:
            qs = tat_ca.filter(user_id=int(m_u.group(1)))
        else:
            qs = qs.filter(Q(user__username__icontains=q) | Q(user__email__icontains=q)
                           | Q(full_name__icontains=q) | Q(id_number__icontains=q)
                           | Q(phone_number__icontains=q)
                           | Q(phone_number__icontains="".join(ch for ch in q if ch.isdigit()).lstrip("0") or q))

    counts = dict(S.objects.values_list("status").annotate(n=Count("id")))
    tabs = [{"key": k, "label": label,
             "count": sum(counts.values()) if k == "all" else counts.get(k, 0),
             "active": k == tab} for k, label in TABS]

    page = Paginator(qs, 20).get_page(request.GET.get("trang"))
    return render(request, "cusc_idv/review_list.html", {
        **site_context(request), "reviewer_name": request.user.username, "messages": get_messages(request),
        "tabs": tabs, "tab": tab, "q": q, "page": page,
        "rows": [_row(s) for s in page.object_list],
    })


@reviewer_required
@require_http_methods(["GET", "POST"])
def review_detail(request, pk):
    sub = get_object_or_404(S.objects.select_related("user", "reviewed_by"), pk=pk)

    if request.method == "POST":
        action = request.POST.get("action")
        if sub.status != S.STATUS_PENDING:
            messages.warning(request, "Hồ sơ này đã được xử lý trước đó.")
        elif action == "approve":
            try:
                services.approve(sub, request.user)
                messages.success(request, f"Đã DUYỆT hồ sơ #{sub.pk} của {sub.user.username}.")
            except services.CccdBindingError as exc:
                messages.error(request, f"Không thể duyệt: {exc}")
        elif action == "reject":
            reason = (request.POST.get("reason") or "").strip()
            if not reason:
                messages.error(request, "Vui lòng nhập lý do từ chối.")
            else:
                services.reject(sub, request.user, reason)
                messages.warning(request, f"Đã TỪ CHỐI hồ sơ #{sub.pk}. Lý do: {reason}")
        return redirect("cusc_idv:review_detail", pk=sub.pk)

    warning = None
    if sub.status == S.STATUS_PENDING:
        warning = check_cccd_binding(sub.user, sub.id_number) or check_age(sub.date_of_birth)

    history = [_row(s) for s in S.objects.filter(user=sub.user).exclude(pk=sub.pk).order_by("-created_at")]
    return render(request, "cusc_idv/review_detail.html", {
        **site_context(request), "reviewer_name": request.user.username, "messages": get_messages(request),
        "sub": sub,
        "row": _row(sub),
        "dob": vn_date(sub.date_of_birth),
        "age": age_on(sub.date_of_birth),
        "warning": warning,
        "history": history,
        "images": [("id_front", "CCCD mặt trước"), ("id_back", "CCCD mặt sau"), ("portrait", "Ảnh chân dung")],
    })
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.23. Tạo file `cusc_idv/views_cert.py`

**Mục đích:** Nút Cấp chứng chỉ: `/api/cusc-idv/chung-chi/?khoa=<mã khóa học>`.

```bash
cat > ~/cusc-idv/cusc_idv/views_cert.py << 'CUSC_EOF'
"""Nut "Cap chung chi": hoc vien bam -> chua xac thuc thi chuyen sang trang xac thuc CCCD,
da xac thuc thi he thong cap chung chi cho khoa hoc da dat.

  /api/cusc-idv/chung-chi/?khoa=<ma khoa hoc>
"""
import logging
from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse

from .congrats import mark_seen
from .models import IdentitySubmission
from .ui import site_context

log = logging.getLogger(__name__)


def _is_verified(user):
    from lms.djangoapps.verify_student.services import IDVerificationService
    return IDVerificationService.user_is_verified(user)


def _course_info(user, key):
    """Ten khoa hoc, da ghi danh chua, diem hien tai, da dat chua."""
    from common.djangoapps.student.models import CourseEnrollment
    from lms.djangoapps.grades.api import CourseGradeFactory
    from openedx.core.djangoapps.content.course_overviews.models import CourseOverview

    info = {"name": str(key), "enrolled": CourseEnrollment.is_enrolled(user, key),
            "percent": 0, "passed": False}
    try:
        info["name"] = CourseOverview.get_from_id(key).display_name
    except Exception:  # pylint: disable=broad-except
        pass
    if info["enrolled"]:
        grade = CourseGradeFactory().read(user, course_key=key)
        info["percent"] = round((grade.percent or 0) * 100)
        info["passed"] = bool(grade.passed)
    return info


def _certificate(user, key):
    """Chung chi da cap (status, link xem) hoac None."""
    from lms.djangoapps.certificates.api import get_certificate_url
    from lms.djangoapps.certificates.models import GeneratedCertificate

    cert = GeneratedCertificate.certificate_for_student(user, key)
    if not cert:
        return None
    url = None
    if cert.status == "downloadable":
        try:
            url = get_certificate_url(user_id=user.id, course_id=key, uuid=cert.verify_uuid)
        except Exception:  # pylint: disable=broad-except
            url = None
    return {"status": cert.status, "url": url}


def _congrats(user, key):
    """Loi chuc mung: ho ten theo CCCD; first=True neu la lan dau xem (hien phao giay)."""
    approved = IdentitySubmission.objects.filter(
        user=user, status=IdentitySubmission.STATUS_APPROVED).order_by("-reviewed_at").first()
    name = (approved.full_name if approved else "") or getattr(getattr(user, "profile", None), "name", "") \
        or user.username
    return {"congrats_name": name, "congrats_first": mark_seen(user, key)}


@login_required
def certificate_request(request):
    from opaque_keys import InvalidKeyError
    from opaque_keys.edx.keys import CourseKey

    # Dau "+" trong ma khoa hoc bi trinh duyet doi thanh dau cach -> doi lai
    raw = (request.GET.get("khoa") or "").strip().replace(" ", "+")
    try:
        key = CourseKey.from_string(raw)
    except InvalidKeyError:
        ctx = site_context(request)
        ctx.update({"username": request.user.username, "state": "bad_course"})
        return render(request, "cusc_idv/cert_request.html", ctx, status=400)

    user = request.user
    ctx = site_context(request)
    ctx.update({"username": user.username, "course_key": str(key)})
    ctx.update(_course_info(user, key))
    course_url = f"/courses/{key}/progress"
    ctx["course_url"] = course_url

    if not ctx["enrolled"]:
        ctx["state"] = "not_enrolled"
        return render(request, "cusc_idv/cert_request.html", ctx)

    cert = _certificate(user, key)
    if cert and cert["status"] == "downloadable":
        ctx.update(state="issued", cert=cert, **_congrats(user, key))
        return render(request, "cusc_idv/cert_request.html", ctx)

    if not ctx["passed"]:
        ctx["state"] = "not_passed"
        return render(request, "cusc_idv/cert_request.html", ctx)

    # Da dat diem nhung chua xac thuc -> bat buoc xac thuc danh tinh truoc
    if not _is_verified(user):
        return redirect(reverse("cusc_idv:verify_page") + "?" + urlencode({"khoa": str(key)}))

    # Da xac thuc -> cap chung chi
    from lms.djangoapps.certificates.generation_handler import generate_certificate_task
    try:
        generate_certificate_task(user, key)
    except Exception:  # pylint: disable=broad-except
        log.exception("CUSC IDV: loi khi cap chung chi %s cho %s", key, user.username)
    cert = _certificate(user, key)
    if cert and cert["status"] == "downloadable":
        ctx.update(state="issued", cert=cert, **_congrats(user, key))
    else:
        approved = IdentitySubmission.objects.filter(
            user=user, status=IdentitySubmission.STATUS_APPROVED).first()
        ctx.update(state="processing", cert=cert, verified_name=approved.full_name if approved else "")
    return render(request, "cusc_idv/cert_request.html", ctx)
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.24. Tạo file `cusc_idv/filters.py`

**Mục đích:** Chặn cấp chứng chỉ khi học viên chưa xác minh CCCD (filter `certificate.creation.requested`).

```bash
cat > ~/cusc-idv/cusc_idv/filters.py << 'CUSC_EOF'
import logging

from openedx_filters import PipelineStep
from openedx_filters.learning.filters import CertificateCreationRequested

log = logging.getLogger(__name__)


class RequireIdentityVerification(PipelineStep):
    """Chan cap chung chi (moi mode, ke ca honor) neu hoc vien chua xac minh CCCD."""

    def run_filter(self, user, course_key, mode, status, grade, generation_mode, **kwargs):  # pylint: disable=arguments-differ
        from lms.djangoapps.verify_student.services import IDVerificationService

        if not IDVerificationService.user_is_verified(user):
            log.info("CUSC IDV: chan cap chung chi %s cho %s - chua xac minh CCCD",
                     course_key, user.username)
            raise CertificateCreationRequested.PreventCertificateCreation(
                "Học viên chưa xác minh danh tính (CCCD)."
            )

        return {
            "user": user, "course_key": course_key, "mode": mode,
            "status": status, "grade": grade, "generation_mode": generation_mode,
        }
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.25. Tạo file `cusc_idv/middleware.py`

**Mục đích:** Chặn luồng xác minh cũ `/verify_student/` và hiển thị giờ Việt Nam trong `/admin/`.

```bash
cat > ~/cusc-idv/cusc_idv/middleware.py << 'CUSC_EOF'
from zoneinfo import ZoneInfo

from django.http import HttpResponseRedirect, JsonResponse
from django.utils import timezone

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
CUSC_VERIFY_URL = "/api/cusc-idv/xac-thuc/"


class AdminVietnamTimezoneMiddleware:
    """Trang /admin/ hien thi va nhap thoi gian theo gio Viet Nam (database van luu UTC)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/admin/"):
            timezone.activate(VN_TZ)
            try:
                return self.get_response(request)
            finally:
                timezone.deactivate()
        return self.get_response(request)


class BlockLegacyIdVerificationMiddleware:
    """A6: chan luong xac minh cu cua Open edX (/verify_student/...).
    - Gui du lieu (POST...) -> 403
    - Mo trang (GET)        -> chuyen sang trang xac thuc CUSC
    - Rieng /verify_student/status/ van cho doc (mot so trang Open edX goi toi)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if path.startswith("/verify_student/") and not path.startswith("/verify_student/status"):
            if request.method not in ("GET", "HEAD"):
                return JsonResponse(
                    {"detail": "Luồng xác minh này đã bị tắt. Vui lòng dùng trang Xác thực danh tính của CUSC."},
                    status=403)
            return HttpResponseRedirect(CUSC_VERIFY_URL)
        return self.get_response(request)
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.26. Tạo file `cusc_idv/admin.py`

**Mục đích:** Ẩn hồ sơ khỏi LMS Admin, chuyển đường dẫn cũ sang trang duyệt riêng.

```bash
cat > ~/cusc-idv/cusc_idv/admin.py << 'CUSC_EOF'
"""Ho so CCCD KHONG con nam trong LMS Administration.

- An khoi menu LMS Admin.
- Moi duong dan cu /admin/cusc_idv/identitysubmission/... tu chuyen sang trang duyet rieng
  /api/cusc-idv/duyet/ (chi Quan tri he thong va Giao vu vao duoc).
"""
from django.contrib import admin
from django.shortcuts import redirect

from .models import IdentitySubmission


def _to_detail(object_id):
    try:
        return redirect("cusc_idv:review_detail", pk=int(object_id))
    except (TypeError, ValueError):
        return redirect("cusc_idv:review_list")


@admin.register(IdentitySubmission)
class IdentitySubmissionAdmin(admin.ModelAdmin):
    def has_module_permission(self, request):
        return False   # khong hien trong menu LMS Admin

    def changelist_view(self, request, extra_context=None):
        return redirect("cusc_idv:review_list")

    def add_view(self, request, form_url="", extra_context=None):
        return redirect("cusc_idv:review_list")

    def change_view(self, request, object_id, form_url="", extra_context=None):
        return _to_detail(object_id)

    def history_view(self, request, object_id, extra_context=None):
        return _to_detail(object_id)

    def delete_view(self, request, object_id, extra_context=None):
        return _to_detail(object_id)
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.27. Tạo file `cusc_idv/management/commands/cusc_idv_giaovu.py`

**Mục đích:** Lệnh thêm / bớt / liệt kê tài khoản Giáo vụ.

```bash
cat > ~/cusc-idv/cusc_idv/management/commands/cusc_idv_giaovu.py << 'CUSC_EOF'
"""Quan ly nhom Giao vu (nguoi duyet ho so CCCD).

  ./manage.py lms cusc_idv_giaovu list
  ./manage.py lms cusc_idv_giaovu add <username>
  ./manage.py lms cusc_idv_giaovu remove <username>
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError

from cusc_idv.permissions import reviewer_group_name


class Command(BaseCommand):
    help = "Them / bot / liet ke thanh vien nhom Giao vu duyet ho so CCCD"

    def add_arguments(self, parser):
        parser.add_argument("action", choices=["list", "add", "remove"])
        parser.add_argument("username", nargs="?")

    def handle(self, *args, **opts):
        group, _ = Group.objects.get_or_create(name=reviewer_group_name())
        action, username = opts["action"], opts["username"]

        if action == "list":
            users = list(group.user_set.values_list("username", flat=True))
            self.stdout.write(f"Nhom '{group.name}': {', '.join(users) if users else '(chua co ai)'}")
            return

        if not username:
            raise CommandError("Can nhap ten dang nhap.")
        try:
            user = get_user_model().objects.get(username=username)
        except get_user_model().DoesNotExist as exc:
            raise CommandError(f"Khong tim thay tai khoan '{username}'.") from exc

        if action == "add":
            user.groups.add(group)
            self.stdout.write(f"Da them {username} vao nhom '{group.name}'.")
        else:
            user.groups.remove(group)
            self.stdout.write(f"Da bo {username} khoi nhom '{group.name}'.")
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.28. Tạo file `cusc_idv/management/commands/cusc_idv_doi_ten_anh.py`

**Mục đích:** Lệnh đổi tên ảnh cũ cho trùng mã hồ sơ (chỉ cần khi nâng cấp từ bản cũ).

```bash
cat > ~/cusc-idv/cusc_idv/management/commands/cusc_idv_doi_ten_anh.py << 'CUSC_EOF'
"""Doi ten anh CCCD da gui truoc day cho trung voi ma ho so.

  ./manage.py lms cusc_idv_doi_ten_anh --thu     # chi XEM truoc se doi file nao, khong doi
  ./manage.py lms cusc_idv_doi_ten_anh           # doi ten that

Truoc:  cusc_idv_private/user_92/3f9a....jpg              (ban 0.5.0)
        cusc_idv_private/u000092_tngoc_005/HS20261114-220612_mat-truoc_1a2b3c4d.jpg   (ban 0.6.0)
Sau:    cusc_idv_private/u000092_tngoc_005/HS-000016_mat-truoc.jpg

Chi doi ten (os.rename), khong chep, khong xoa noi dung anh. Thu muc cu (user_<id>) con trong sau khi
chuyen het anh se duoc go bo (chi go thu muc RONG); them --giu-thu-muc-rong de giu lai.
"""
import os

from django.conf import settings
from django.core.management.base import BaseCommand

from cusc_idv.models import IdentitySubmission


class Command(BaseCommand):
    help = "Doi ten anh CCCD cu cho trung voi ma ho so (HS-000016_mat-truoc.jpg)"

    def add_arguments(self, parser):
        parser.add_argument("--thu", action="store_true", help="Chi xem truoc, khong doi ten")
        parser.add_argument("--giu-thu-muc-rong", action="store_true", help="Khong go thu muc cu da rong")

    def handle(self, *args, **opts):
        thu = opts["thu"]
        tong = 0
        thu_muc_cu = set()
        for sub in IdentitySubmission.objects.select_related("user").order_by("pk"):
            for old, new in sub.doi_ten_anh(thu=thu):
                tong += 1
                thu_muc_cu.add(os.path.dirname(old))
                self.stdout.write(f"{'SE DOI' if thu else 'DA DOI'} | {sub.ma_ho_so} | {old} -> {new}")
        self.stdout.write(f"TONG: {tong} anh {'se duoc doi ten (chay lai khong co --thu de doi that)' if thu else 'da doi ten'}")

        if thu or opts["giu_thu_muc_rong"]:
            return
        root = settings.CUSC_IDV_PRIVATE_ROOT
        for rel in sorted(thu_muc_cu):
            path = os.path.join(root, rel)
            if rel and os.path.isdir(path) and not os.listdir(path):
                os.rmdir(path)      # chi go thu muc RONG
                self.stdout.write(f"GO THU MUC RONG | {rel}/")
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.29. Tạo file `cusc_idv/templates/cusc_idv/_site_header.html`

**Mục đích:** Đầu trang chung giống các MFE: logo + tên hệ thống, Trang chủ, Các khóa học, menu tài khoản, dải màu tiêu đề.

```bash
cat > ~/cusc-idv/cusc_idv/templates/cusc_idv/_site_header.html << 'CUSC_EOF'
{% comment %}
  Dau trang dung chung cho cac trang cusc-idv (xac thuc, cap chung chi, duyet ho so).
  Giong header cac MFE: logo + ten he thong, "Trang chu", "Cac khoa hoc", menu tai khoan.
  Dia chi lay tu cusc_idv/ui.py (site_context). Bien "band_title"/"band_text": dai mau tieu de (tuy chon).
{% endcomment %}
<style>
  .cusc-hd { background: #fff; border-bottom: 1px solid #e5e7eb; box-shadow: 0 1px 3px rgba(16,24,40,.06);
             position: sticky; top: 0; z-index: 50; font-family: "Inter", "Segoe UI", Roboto, Arial, sans-serif; }
  .cusc-hd__in { max-width: 1180px; margin: 0 auto; padding: 0 20px; height: 64px;
                 display: flex; align-items: center; gap: 28px; }
  .cusc-hd__brand { display: flex; align-items: center; gap: 10px; text-decoration: none; color: #0b3d91;
                    font-weight: 800; font-size: 19px; white-space: nowrap; }
  .cusc-hd__brand img { height: 34px; width: auto; display: block; }
  .cusc-hd__nav { display: flex; gap: 22px; }
  .cusc-hd__nav a { color: #374151; text-decoration: none; font-size: 15px; font-weight: 500;
                    padding: 6px 0; border-bottom: 2px solid transparent; }
  .cusc-hd__nav a:hover { color: #0b3d91; border-bottom-color: #0b3d91; }
  .cusc-hd__user { position: relative; margin-left: auto; }
  .cusc-hd__user summary { list-style: none; cursor: pointer; display: flex; align-items: center; gap: 8px;
                           padding: 8px 12px; border: 1px solid #e5e7eb; border-radius: 8px; color: #1f2933;
                           font-size: 15px; background: #fff; user-select: none; }
  .cusc-hd__user summary::-webkit-details-marker { display: none; }
  .cusc-hd__user summary svg { width: 18px; height: 18px; fill: #1f2933; }
  .cusc-hd__menu { position: absolute; right: 0; top: calc(100% + 6px); background: #fff; border: 1px solid #e5e7eb;
                   border-radius: 10px; box-shadow: 0 10px 30px rgba(16,24,40,.12); min-width: 230px; padding: 6px; }
  .cusc-hd__menu a { display: block; padding: 9px 12px; border-radius: 6px; color: #1f2933; text-decoration: none;
                     font-size: 14.5px; }
  .cusc-hd__menu a:hover { background: #f1f5fb; color: #0b3d91; }
  .cusc-hd__menu hr { border: 0; border-top: 1px solid #eef0f4; margin: 6px 0; }
  .cusc-band { background: linear-gradient(90deg, #0b4f9c 0%, #0e7fa3 55%, #16b37b 100%); color: #fff; }
  .cusc-band__in { max-width: 860px; margin: 0 auto; padding: 30px 20px 34px; }
  .cusc-band h1 { margin: 0 0 6px; font-size: 28px; line-height: 1.25; color: #fff; }
  .cusc-band p { margin: 0; opacity: .92; }
  .cusc-ft { color: #6b7280; font-size: 13px; text-align: center; padding: 8px 20px 28px; }
  .cusc-ft a { color: #6b7280; }
  @media (max-width: 720px) { .cusc-hd__nav { display: none; } .cusc-hd__brand span { display: none; } }
</style>
<header class="cusc-hd"><div class="cusc-hd__in">
  <a class="cusc-hd__brand" href="{{ site.home }}"><img src="{{ site.logo }}" alt="" onerror="this.style.display='none'"><span>{{ site.name }}</span></a>
  <nav class="cusc-hd__nav">
    <a href="{{ site.home }}">Trang chủ</a>
    <a href="{{ site.courses }}">Các khóa học</a>
  </nav>
  {% if site.username %}
  <details class="cusc-hd__user">
    <summary><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 12a5 5 0 1 0 0-10 5 5 0 0 0 0 10zm0 2c-4.4 0-9 2.2-9 5v3h18v-3c0-2.8-4.6-5-9-5z"/></svg>{{ site.username }} ▾</summary>
    <div class="cusc-hd__menu">
      <a href="{{ site.dashboard }}">Trang học viên</a>
      <a href="{{ site.profile }}">Hồ sơ</a>
      <a href="{{ site.account }}">Tài khoản</a>
      <a href="{{ site.verify }}">Xác thực danh tính</a>
      {% if site.review %}<a href="{{ site.review }}">Duyệt hồ sơ CCCD</a>{% endif %}
      <hr><a href="{{ site.logout }}">Đăng xuất</a>
    </div>
  </details>
  {% endif %}
</div></header>
{% if band_title %}
<section class="cusc-band"><div class="cusc-band__in">
  <h1>{{ band_title }}</h1>{% if band_text %}<p>{{ band_text }}</p>{% endif %}
</div></section>
{% endif %}
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.30. Tạo file `cusc_idv/templates/cusc_idv/_site_footer.html`

**Mục đích:** Chân trang chung.

```bash
cat > ~/cusc-idv/cusc_idv/templates/cusc_idv/_site_footer.html << 'CUSC_EOF'
<footer class="cusc-ft">© {% now "Y" %} {{ site.name }} · <a href="{{ site.home }}">Trang chủ</a> · <a href="{{ site.verify }}">Xác thực danh tính</a></footer>
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.31. Tạo file `cusc_idv/templates/cusc_idv/review_base.html`

**Mục đích:** Khung chung của trang duyệt.

```bash
cat > ~/cusc-idv/cusc_idv/templates/cusc_idv/review_base.html << 'CUSC_EOF'
<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{% block title %}Duyệt hồ sơ CCCD{% endblock %} | CUSC</title>
<style>
  :root {
    --c-primary: #0A3055; --c-accent: #9D0054; --c-bg: #f4f6f9; --c-card: #fff;
    --c-text: #1f2933; --c-muted: #6b7280; --c-line: #e3e7ee;
    --c-ok: #15803d; --c-warn: #b45309; --c-err: #b91c1c; --radius: 14px;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--c-bg); color: var(--c-text);
         font-family: "Inter", "Segoe UI", Roboto, Arial, sans-serif; font-size: 15px; line-height: 1.55; }
  a { color: var(--c-primary); }
  .subbar { background: #fff; border-bottom: 1px solid var(--c-line); }
  .subbar__in { max-width: 1180px; margin: 0 auto; padding: 12px 20px; display: flex; align-items: center;
                justify-content: space-between; gap: 12px; flex-wrap: wrap; font-size: 14.5px; }
  .subbar__in b { color: var(--c-primary); font-size: 16px; }
  .topbar { background: var(--c-primary); color: #fff; }
  .topbar__in { max-width: 1180px; margin: 0 auto; padding: 14px 20px; display: flex;
                align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
  .brand { font-weight: 700; } .brand span { opacity: .7; font-weight: 400; margin-left: 6px; }
  .topbar a { color: #fff; opacity: .85; text-decoration: none; font-size: 14px; }
  .topbar a:hover { opacity: 1; text-decoration: underline; }
  .wrap { max-width: 1180px; margin: 0 auto; padding: 24px 20px 48px; }
  h1 { margin: 0 0 4px; font-size: 26px; color: var(--c-primary); }
  .sub { margin: 0 0 20px; color: var(--c-muted); }
  .card { background: var(--c-card); border: 1px solid var(--c-line); border-radius: var(--radius);
          box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 8px 24px rgba(16,24,40,.05); padding: 20px; margin-bottom: 18px; }
  .msg { border-radius: 10px; padding: 12px 14px; margin-bottom: 14px; border: 1px solid; }
  .msg.success { background: #ecfdf3; border-color: #a7f3c5; color: #14532d; }
  .msg.warning { background: #fffbeb; border-color: #fde68a; color: #78350f; }
  .msg.error { background: #fef2f2; border-color: #fecaca; color: #7f1d1d; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12.5px; font-weight: 600; white-space: nowrap; }
  .st-pending { background: #fef3c7; color: #78350f; }
  .st-approved { background: #dcfce7; color: #14532d; }
  .st-rejected { background: #fee2e2; color: #7f1d1d; }
  .btn { display: inline-flex; align-items: center; justify-content: center; gap: 8px; padding: 10px 18px;
         font-size: 15px; font-weight: 600; border-radius: 10px; border: 2px solid var(--c-primary);
         cursor: pointer; text-decoration: none; background: #fff; color: var(--c-primary); }
  .btn-primary { background: var(--c-primary); color: #fff; }
  .btn-ok { background: var(--c-ok); border-color: var(--c-ok); color: #fff; }
  .btn-err { background: var(--c-err); border-color: var(--c-err); color: #fff; }
  .btn:hover { filter: brightness(1.08); }
  {% block extra_css %}{% endblock %}
</style>
</head>
<body>
  {% include "cusc_idv/_site_header.html" %}
  <div class="subbar"><div class="subbar__in">
    <b>Duyệt xác thực danh tính</b>
    <span>{{ reviewer_name }} · <a href="{% url 'cusc_idv:review_list' %}">Danh sách hồ sơ</a></span>
  </div></div>
  <main class="wrap">
    {% for m in messages %}<div class="msg {{ m.tags }}">{{ m }}</div>{% endfor %}
    {% block content %}{% endblock %}
  </main>
  {% include "cusc_idv/_site_footer.html" %}
</body>
</html>
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.32. Tạo file `cusc_idv/templates/cusc_idv/review_list.html`

**Mục đích:** Giao diện danh sách hồ sơ.

```bash
cat > ~/cusc-idv/cusc_idv/templates/cusc_idv/review_list.html << 'CUSC_EOF'
{% extends "cusc_idv/review_base.html" %}
{% block title %}Danh sách hồ sơ CCCD{% endblock %}
{% block extra_css %}
  .tabs { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }
  .tab { padding: 8px 14px; border-radius: 999px; background: #fff; border: 1px solid var(--c-line);
         text-decoration: none; color: var(--c-text); font-weight: 600; font-size: 14px; }
  .tab.active { background: var(--c-primary); border-color: var(--c-primary); color: #fff; }
  .tab .n { opacity: .7; margin-left: 4px; }
  .search { display: flex; gap: 8px; margin-bottom: 14px; }
  .search input { flex: 1; padding: 10px 12px; border: 1px solid #cfd6e0; border-radius: 10px; font-size: 15px; }
  table { width: 100%; border-collapse: collapse; }
  th, td { text-align: left; padding: 11px 10px; border-bottom: 1px solid var(--c-line); font-size: 14px; }
  th { color: var(--c-muted); font-weight: 600; font-size: 13px; text-transform: uppercase; letter-spacing: .3px; }
  tbody tr { cursor: pointer; }
  tbody tr:hover { background: #f6f8fb; }
  .empty { text-align: center; color: var(--c-muted); padding: 30px 0; }
  .pager { display: flex; gap: 8px; justify-content: flex-end; align-items: center; margin-top: 12px; color: var(--c-muted); }
  @media (max-width: 760px) { .hide-sm { display: none; } }
{% endblock %}
{% block content %}
  <h1>Hồ sơ xác thực danh tính</h1>
  <p class="sub">Đối chiếu ảnh chân dung với ảnh trên CCCD, sau đó duyệt hoặc từ chối.</p>

  <div class="tabs">
    {% for t in tabs %}
      <a class="tab {% if t.active %}active{% endif %}" href="?tt={{ t.key }}{% if q %}&q={{ q|urlencode }}{% endif %}">{{ t.label }}<span class="n">({{ t.count }})</span></a>
    {% endfor %}
  </div>

  <form class="search" method="get">
    <input type="hidden" name="tt" value="{{ tab }}">
    <input type="text" name="q" value="{{ q }}" placeholder="Tìm theo mã hồ sơ (HS-000016), mã tài khoản (u000092), tên đăng nhập, email, họ tên, số CCCD, số điện thoại">
    <button class="btn btn-primary" type="submit">Tìm</button>
  </form>

  <div class="card" style="padding:6px 14px">
    <table>
      <thead><tr>
        <th>Mã hồ sơ</th><th>Học viên</th><th>Họ tên trên CCCD</th><th class="hide-sm">Số CCCD</th>
        <th class="hide-sm">Ngày gửi</th><th>Trạng thái</th><th class="hide-sm">Người duyệt</th>
      </tr></thead>
      <tbody>
        {% for r in rows %}
          <tr onclick="location.href='{% url 'cusc_idv:review_detail' r.obj.pk %}'">
            <td>{{ r.obj.ma_ho_so }}</td>
            <td><a href="{% url 'cusc_idv:review_detail' r.obj.pk %}">{{ r.obj.user.username }}</a></td>
            <td>{{ r.obj.full_name }}</td>
            <td class="hide-sm">{{ r.masked }}</td>
            <td class="hide-sm">{{ r.created }}</td>
            <td><span class="badge st-{{ r.obj.status }}">{{ r.obj.get_status_display }}</span></td>
            <td class="hide-sm">{{ r.reviewer|default:"—" }}</td>
          </tr>
        {% empty %}
          <tr><td colspan="7" class="empty">Không có hồ sơ nào.</td></tr>
        {% endfor %}
      </tbody>
    </table>
  </div>

  {% if page.paginator.num_pages > 1 %}
    <div class="pager">
      {% if page.has_previous %}<a class="btn" href="?tt={{ tab }}&q={{ q|urlencode }}&trang={{ page.previous_page_number }}">← Trước</a>{% endif %}
      <span>Trang {{ page.number }} / {{ page.paginator.num_pages }}</span>
      {% if page.has_next %}<a class="btn" href="?tt={{ tab }}&q={{ q|urlencode }}&trang={{ page.next_page_number }}">Sau →</a>{% endif %}
    </div>
  {% endif %}
{% endblock %}
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.33. Tạo file `cusc_idv/templates/cusc_idv/review_detail.html`

**Mục đích:** Giao diện chi tiết hồ sơ, nút Duyệt / Từ chối.

```bash
cat > ~/cusc-idv/cusc_idv/templates/cusc_idv/review_detail.html << 'CUSC_EOF'
{% extends "cusc_idv/review_base.html" %}
{% block title %}Hồ sơ #{{ sub.pk }}{% endblock %}
{% block extra_css %}
  .head { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }
  .back { text-decoration: none; font-weight: 600; }
  .grid { display: grid; grid-template-columns: 380px 1fr; gap: 18px; align-items: start; }
  @media (max-width: 900px) { .grid { grid-template-columns: 1fr; } }
  dl { display: grid; grid-template-columns: 110px minmax(0, 1fr); gap: 8px 12px; margin: 0; }
  dd.mot-dong { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; word-break: normal; }
  dt { color: var(--c-muted); } dd { margin: 0; font-weight: 600; word-break: break-word; }
  .imgs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
  @media (max-width: 700px) { .imgs { grid-template-columns: 1fr; } }
  .imgs figure { margin: 0; }
  .imgs img { width: 100%; height: 220px; object-fit: contain; background: #f1f3f6; border: 1px solid var(--c-line);
              border-radius: 10px; cursor: zoom-in; }
  .imgs figcaption { text-align: center; color: var(--c-muted); font-size: 13px; margin-top: 6px; }
  .warn { background: #fffbeb; border: 1px solid #fde68a; color: #78350f; border-radius: 10px; padding: 12px 14px; margin-bottom: 14px; }
  .actions h3 { margin: 0 0 12px; font-size: 17px; }
  .actions textarea { width: 100%; min-height: 80px; padding: 10px 12px; border: 1px solid #cfd6e0;
                      border-radius: 10px; font: inherit; margin: 8px 0 10px; }
  .hist td, .hist th { padding: 8px 6px; border-bottom: 1px solid var(--c-line); font-size: 14px; text-align: left; }
  .hist { width: 100%; border-collapse: collapse; }
{% endblock %}
{% block content %}
  <div class="head">
    <div>
      <a class="back" href="{% url 'cusc_idv:review_list' %}">← Danh sách hồ sơ</a>
      <h1 style="margin-top:6px">Hồ sơ {{ sub.ma_ho_so }} · {{ sub.user.username }}</h1>
    </div>
    <span class="badge st-{{ sub.status }}" style="font-size:14px;padding:6px 14px">{{ sub.get_status_display }}</span>
  </div>

  {% if warning %}<div class="warn">⚠️ <b>Cảnh báo:</b> {{ warning }}</div>{% endif %}

  <div class="grid">
    <div>
      <div class="card">
        <dl>
          <dt>Mã hồ sơ</dt><dd>{{ sub.ma_ho_so }}</dd>
          <dt>Tài khoản</dt><dd>{{ sub.user.username }} (ID {{ sub.user_id }})</dd>
          <dt>Email</dt><dd class="mot-dong" title="{{ sub.user.email }}">{{ sub.user.email }}</dd>
          <dt>Họ tên (QR)</dt><dd>{{ sub.full_name }}</dd>
          <dt>Số CCCD</dt><dd>{{ sub.id_number }}</dd>
          <dt>Ngày sinh</dt><dd>{{ dob }}</dd>
          <dt>Số điện thoại</dt><dd>{% if sub.phone_number %}<a href="tel:{{ sub.phone_number }}">{{ sub.phone_display }}</a>{% else %}—{% endif %}</dd>
          <dt>Ngày gửi</dt><dd>{{ row.created }}</dd>
          {% if sub.status != "pending" %}
            <dt>Người duyệt</dt><dd>{{ row.reviewer|default:"—" }}</dd>
            <dt>Thời điểm</dt><dd>{{ row.reviewed }}</dd>
            {% if sub.reject_reason %}<dt>Lý do từ chối</dt><dd>{{ sub.reject_reason }}</dd>{% endif %}
          {% endif %}
        </dl>
      </div>

      <div class="card actions">
        {% if sub.status == "pending" %}
          <h3>Xử lý hồ sơ</h3>
          <form method="post" onsubmit="return confirm('Xác nhận DUYỆT hồ sơ này?');">
            {% csrf_token %}<input type="hidden" name="action" value="approve">
            <button class="btn btn-ok" type="submit" style="width:100%">✅ Duyệt hồ sơ</button>
          </form>
          <form method="post" style="margin-top:14px" onsubmit="return confirm('Xác nhận TỪ CHỐI hồ sơ này?');">
            {% csrf_token %}<input type="hidden" name="action" value="reject">
            <label for="reason"><b>Lý do từ chối</b> (học viên sẽ thấy)</label>
            <textarea id="reason" name="reason" placeholder="Ví dụ: Ảnh chân dung không khớp với ảnh trên CCCD"></textarea>
            <button class="btn btn-err" type="submit" style="width:100%">❌ Từ chối</button>
          </form>
        {% else %}
          <h3>Hồ sơ đã được xử lý</h3>
          <p style="margin:0;color:var(--c-muted)">Không thể thay đổi kết quả.</p>
        {% endif %}
      </div>
    </div>

    <div>
      <div class="card">
        <div class="imgs">
          {% for field, label in images %}
            <figure>
              <a href="{% url 'cusc_idv:image' sub.pk field %}" target="_blank" rel="noopener">
                <img src="{% url 'cusc_idv:image' sub.pk field %}" alt="{{ label }}"></a>
              <figcaption>{{ label }}</figcaption>
            </figure>
          {% endfor %}
        </div>
        <p style="margin:12px 0 0;color:var(--c-muted);font-size:13px">Bấm vào ảnh để xem cỡ lớn. Đối chiếu khuôn mặt ở ảnh chân dung với ảnh trên CCCD.</p>
        <p style="margin:6px 0 0;color:var(--c-muted);font-size:12.5px;word-break:break-all">Thư mục ảnh trên server: <code>cusc_idv_private/{{ sub.thu_muc_anh }}</code></p>
      </div>

      {% if history %}
        <div class="card">
          <h3 style="margin:0 0 10px;font-size:17px">Các lần gửi khác của học viên này</h3>
          <table class="hist">
            <tr><th>#</th><th>Ngày gửi</th><th>Số CCCD</th><th>Trạng thái</th><th>Lý do</th></tr>
            {% for h in history %}
              <tr><td><a href="{% url 'cusc_idv:review_detail' h.obj.pk %}">{{ h.obj.pk }}</a></td>
                  <td>{{ h.created }}</td><td>{{ h.masked }}</td>
                  <td><span class="badge st-{{ h.obj.status }}">{{ h.obj.get_status_display }}</span></td>
                  <td>{{ h.obj.reject_reason|default:"—" }}</td></tr>
            {% endfor %}
          </table>
        </div>
      {% endif %}
    </div>
  </div>
{% endblock %}
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.34. Tạo file `cusc_idv/templates/cusc_idv/verify.html`

**Mục đích:** Giao diện trang xác thực của học viên (5 mục, chọn quốc gia có cờ cho số điện thoại). File dài, dán một lần cả khung.

```bash
cat > ~/cusc-idv/cusc_idv/templates/cusc_idv/verify.html << 'CUSC_EOF'
<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Xác thực danh tính | CUSC</title>
<style>
  :root {
    --c-primary: #0A3055;      /* mau chinh (doi theo brand CUSC neu can) */
    --c-accent:  #9D0054;      /* mau nhan */
    --c-bg:      #f4f6f9;
    --c-card:    #ffffff;
    --c-text:    #1f2933;
    --c-muted:   #6b7280;
    --c-line:    #e3e7ee;
    --c-ok:      #15803d;
    --c-warn:    #b45309;
    --c-err:     #b91c1c;
    --radius:    14px;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: var(--c-bg); color: var(--c-text);
    font-family: "Inter", "Segoe UI", Roboto, Arial, sans-serif; font-size: 15px; line-height: 1.55;
  }
  .topbar { background: var(--c-primary); color: #fff; }
  .topbar__in {
    max-width: 860px; margin: 0 auto; padding: 14px 20px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }
  .brand { font-weight: 700; letter-spacing: .2px; }
  .brand span { opacity: .7; font-weight: 400; margin-left: 6px; }
  .topbar a { color: #fff; opacity: .85; text-decoration: none; font-size: 14px; }
  .topbar a:hover { opacity: 1; text-decoration: underline; }

  .wrap { max-width: 860px; margin: 0 auto; padding: 28px 20px 48px; }
  .hero h1 { margin: 0 0 4px; font-size: 28px; color: var(--c-primary); }
  .hero p { margin: 0 0 22px; color: var(--c-muted); }

  .alert { border-radius: var(--radius); padding: 16px 18px; margin-bottom: 20px; border: 1px solid; }
  .alert b { display: block; font-size: 16px; margin-bottom: 4px; }
  .alert p { margin: 0; }
  .alert.ok   { background: #ecfdf3; border-color: #a7f3c5; color: #14532d; }
  .alert.info { background: #eef4fb; border-color: #c4d7ee; color: #0a3055; }
  .alert.warn { background: #fffbeb; border-color: #fde68a; color: #78350f; }
  .alert.err  { background: #fef2f2; border-color: #fecaca; color: #7f1d1d; }

  .card {
    background: var(--c-card); border: 1px solid var(--c-line); border-radius: var(--radius);
    box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 8px 24px rgba(16,24,40,.05);
    padding: 24px; margin-bottom: 18px;
  }
  .sec-title { display: flex; align-items: center; gap: 12px; margin: 0 0 4px; font-size: 18px; }
  .num {
    width: 30px; height: 30px; border-radius: 50%; flex: none;
    display: inline-flex; align-items: center; justify-content: center;
    background: var(--c-primary); color: #fff; font-size: 14px; font-weight: 700;
  }
  .sec-desc { margin: 0 0 18px 42px; color: var(--c-muted); font-size: 14px; }

  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  @media (max-width: 640px) { .grid2 { grid-template-columns: 1fr; } .sec-desc { margin-left: 0; } }

  .field { margin-bottom: 14px; }
  .field label, .lbl { display: block; font-weight: 600; margin-bottom: 6px; }
  .field input[type=text], .field input[type=date] {
    width: 100%; padding: 11px 13px; font-size: 15px; color: var(--c-text);
    border: 1px solid #cfd6e0; border-radius: 10px; background: #fff; outline: none;
    transition: border-color .15s, box-shadow .15s;
  }
  .field input:focus { border-color: var(--c-primary); box-shadow: 0 0 0 3px rgba(10,48,85,.15); }
  .hint { font-size: 12.5px; color: var(--c-muted); margin-top: 4px; }

  /* Tai anh CCCD */
  .drop {
    position: relative; display: flex; align-items: center; justify-content: center;
    min-height: 190px; border: 2px dashed #c6cfdb; border-radius: 12px; background: #fafbfd;
    cursor: pointer; overflow: hidden; text-align: center; transition: .15s;
  }
  .drop:hover, .drop.drag { border-color: var(--c-primary); background: #f1f5fb; }
  .drop input { position: absolute; inset: 0; opacity: 0; cursor: pointer; }
  .drop img { display: none; width: 100%; height: 190px; object-fit: contain; background: #f6f7f9; }
  .drop.has-img { border-style: solid; }
  .drop.has-img img { display: block; }
  .drop.has-img .drop__empty { display: none; }
  .drop__empty { padding: 16px; color: var(--c-muted); font-size: 14px; }
  .drop__icon { font-size: 26px; color: var(--c-primary); display: block; margin-bottom: 6px; }
  .drop__empty strong { color: var(--c-text); display: block; }
  .drop__busy {
    position: absolute; inset: 0; display: none; align-items: center; justify-content: center;
    background: rgba(255,255,255,.85); font-weight: 600; color: var(--c-primary); gap: 10px;
  }
  .drop.busy .drop__busy { display: flex; }
  .spin {
    width: 18px; height: 18px; border-radius: 50%;
    border: 3px solid rgba(10,48,85,.2); border-top-color: var(--c-primary); animation: sp 0.8s linear infinite;
  }
  @keyframes sp { to { transform: rotate(360deg); } }
  .qr-msg { font-size: 13.5px; margin-top: 8px; }
  .qr-msg.ok { color: var(--c-ok); }
  .qr-msg.err { color: var(--c-err); }

  /* Thong tin doc tu QR */
  .info-empty {
    border: 1px dashed #cfd6e0; border-radius: 12px; padding: 22px; text-align: center; color: var(--c-muted);
  }
  .info-card { border: 1px solid #bfe3cc; background: #f3fbf6; border-radius: 12px; padding: 18px 20px; }
  .info-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 12px; flex-wrap: wrap; }
  .badge {
    display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px;
    background: #dcfce7; color: #14532d; font-size: 12.5px; font-weight: 600;
  }
  .info-grid { display: grid; grid-template-columns: 150px 1fr; gap: 8px 16px; margin: 0; }
  .info-grid dt { color: var(--c-muted); }
  .info-grid dd { margin: 0; font-weight: 600; }
  .info-note { margin: 12px 0 0; font-size: 13px; color: var(--c-muted); }
  @media (max-width: 640px) { .info-grid { grid-template-columns: 1fr; } .info-grid dd { margin-bottom: 6px; } }

  /* Camera */
  .cam { max-width: 520px; margin: 0 auto; }
  .cam__frame {
    position: relative; aspect-ratio: 4 / 3; border-radius: 14px; overflow: hidden; background: #1b1f26;
  }
  .cam__frame video, .cam__frame img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .cam__frame video { transform: scaleX(-1); }
  .cam__guide {
    position: absolute; top: 50%; left: 50%; width: 44%; aspect-ratio: 3 / 4;
    transform: translate(-50%, -50%); border: 3px dashed rgba(255,255,255,.9); border-radius: 50%;
    box-shadow: 0 0 0 9999px rgba(0,0,0,.38); pointer-events: none;
  }
  .cam__count {
    position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
    color: #fff; font-size: 92px; font-weight: 800; text-shadow: 0 4px 24px rgba(0,0,0,.5);
  }
  .cam__empty {
    position: absolute; inset: 0; display: flex; flex-direction: column;
    align-items: center; justify-content: center; color: rgba(255,255,255,.85); gap: 10px;
  }
  .cam__empty .ic { font-size: 44px; }
  .cam__bar { display: flex; justify-content: center; gap: 10px; margin-top: 14px; }
  .cam[data-mode="idle"] .show-live, .cam[data-mode="idle"] .show-done,
  .cam[data-mode="live"] .show-idle, .cam[data-mode="live"] .show-done,
  .cam[data-mode="done"] .show-idle, .cam[data-mode="done"] .show-live { display: none !important; }
  .tips { max-width: 520px; margin: 14px auto 0; padding-left: 20px; color: var(--c-muted); font-size: 13.5px; }
  .cam-err { max-width: 520px; margin: 12px auto 0; color: var(--c-warn); font-size: 14px; text-align: center; }

  /* Nut */
  .btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 8px;
    padding: 11px 20px; font-size: 15px; font-weight: 600; border-radius: 10px;
    border: 2px solid var(--c-primary); cursor: pointer; transition: .15s; text-decoration: none;
  }
  .btn-primary { background: var(--c-primary); color: #fff; }
  .btn-primary:hover { filter: brightness(1.12); }
  .btn-outline { background: #fff; color: var(--c-primary); }
  .btn-outline:hover { background: #f1f5fb; }
  .btn-accent { background: var(--c-accent); border-color: var(--c-accent); color: #fff; }
  .btn-accent:hover { filter: brightness(1.1); }
  .btn:disabled { opacity: .55; cursor: not-allowed; }
  .btn-lg { padding: 13px 28px; font-size: 16px; }

  .consent {
    display: flex; gap: 12px; align-items: flex-start; padding: 14px 16px;
    background: #f6f8fb; border-radius: 10px; font-size: 14px; margin-bottom: 18px;
  }
  .consent input { margin-top: 3px; width: 18px; height: 18px; accent-color: var(--c-primary); flex: none; }
  .form-err {
    display: none; background: #fef2f2; border: 1px solid #fecaca; color: #7f1d1d;
    border-radius: 10px; padding: 12px 14px; margin-bottom: 16px; font-size: 14px;
  }
  .submit-row { display: flex; justify-content: flex-end; }
  .note { text-align: center; color: var(--c-muted); font-size: 13px; margin-top: 8px; }
  .loading { text-align: center; color: var(--c-muted); padding: 40px 0; }

  /* So dien thoai */
  .phone-box { max-width: 460px; }
  .phone-box .lbl .req { color: var(--c-err); }
  .phone-input {
    display: flex; align-items: center; gap: 10px; height: 52px; padding: 0 14px;
    border: 1.5px solid #cfd6e0; border-radius: 12px; background: #fff; transition: border-color .15s, box-shadow .15s;
  }
  .phone-input:focus-within { border-color: var(--c-primary); box-shadow: 0 0 0 3px rgba(10,48,85,.15); }
  .phone-input.ok { border-color: var(--c-ok); }
  .phone-input.err { border-color: var(--c-err); box-shadow: 0 0 0 3px rgba(185,28,28,.10); }
  .phone-ic {
    width: 32px; height: 32px; border-radius: 50%; flex: none; display: inline-flex; align-items: center; justify-content: center;
    background: #eef4fb; font-size: 16px;
  }
  .phone-cc { color: var(--c-muted); font-weight: 600; padding-right: 10px; border-right: 1px solid var(--c-line); }
  .phone-input input {
    flex: 1; min-width: 0; border: 0; outline: none; background: transparent;
    font-size: 17px; font-weight: 600; letter-spacing: .5px; color: var(--c-text);
  }
  .phone-input input::placeholder { color: #a3acb9; font-weight: 400; letter-spacing: 0; }
  .phone-state { font-weight: 700; font-size: 15px; display: none; }
  .phone-input.ok .phone-state { display: inline; color: var(--c-ok); }
  .phone-msg { font-size: 13px; color: var(--c-muted); margin-top: 6px; }
  .phone-msg.ok { color: var(--c-ok); }
  .phone-msg.err { color: var(--c-err); }
  .phone-note { margin: 14px 0 0; font-size: 13px; color: var(--c-muted); }

  /* Chon quoc gia cho so dien thoai */
  .phone-input { position: relative; padding-left: 6px; }
  .cc-btn {
    display: inline-flex; align-items: center; gap: 6px; height: 40px; padding: 0 10px; flex: none;
    border: 0; border-right: 1px solid var(--c-line); border-radius: 8px 0 0 8px; background: transparent;
    font: inherit; font-weight: 600; color: var(--c-text); cursor: pointer;
  }
  .cc-btn:hover, .cc-btn[aria-expanded="true"] { background: #f2f5f9; }
  .cc-flag { display: inline-flex; flex: none; line-height: 1; }
  .cc-flag img { width: 24px; height: 18px; border-radius: 3px; object-fit: cover; display: block;
                 box-shadow: 0 0 0 1px rgba(15,23,42,.12); }
  .cc-flag.txt, .cc-item .cc-flag.txt {
    font-size: 11px; font-weight: 700; color: #fff; background: var(--c-primary); border-radius: 4px; padding: 3px 5px;
  }
  .cc-caret { font-size: 11px; color: var(--c-muted); }
  .cc-panel {
    position: absolute; left: 0; right: 0; top: calc(100% + 6px); z-index: 50; background: #fff;
    border: 1px solid var(--c-line); border-radius: 12px; box-shadow: 0 12px 32px rgba(15,23,42,.16); overflow: hidden;
  }
  .phone-input .cc-panel input.cc-search {
    display: block; width: 100%; box-sizing: border-box; height: 44px; padding: 0 14px; border: 0;
    border-bottom: 1px solid var(--c-line); font-size: 15px; font-weight: 400; letter-spacing: 0; outline: none;
  }
  .cc-list { list-style: none; margin: 0; padding: 4px 0; max-height: 264px; overflow-y: auto; }
  .cc-item { display: flex; align-items: center; gap: 10px; padding: 9px 14px; cursor: pointer; font-size: 15px; }
  .cc-item .cc-name { flex: 1; }
  .cc-item .cc-code { color: var(--c-muted); font-variant-numeric: tabular-nums; }
  .cc-item.active, .cc-item:hover { background: #eef4fb; }
  .cc-item.sel .cc-name { font-weight: 700; color: var(--c-primary); }
  .cc-empty { padding: 14px; color: var(--c-muted); font-size: 14px; }
  /* Ho so cua ban (0.6.3) */
  .hs-info { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px 18px; margin: 8px 0 16px; }
  .hs-info span { display: block; font-size: 12.5px; color: var(--c-muted); }
  .hs-info b { font-size: 15px; }
  .hs-imgs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
  @media (max-width: 640px) { .hs-imgs { grid-template-columns: 1fr; } }
  .hs-imgs figure { margin: 0; text-align: center; }
  .hs-img { height: 170px; border: 1px solid var(--c-line); border-radius: 10px; background: #eef1f6; display: flex;
            align-items: center; justify-content: center; overflow: hidden; font-size: 30px; color: #9aa4b2; }
  .hs-img img { width: 100%; height: 100%; object-fit: contain; background: #fff; }
  .hs-imgs figcaption { font-size: 13px; color: var(--c-muted); margin-top: 6px; }
  .hs-act { text-align: center; margin: 14px 0 6px; }
</style>
</head>
<body>
  {% include "cusc_idv/_site_header.html" with band_title="Xác thực danh tính" band_text="Xác minh danh tính bằng Căn cước công dân gắn chip. Chỉ mất khoảng 3 phút và chỉ cần làm 1 lần cho mọi khóa học." %}

  <main class="wrap">

    <div id="certNote" class="alert info" hidden></div>
    <div id="status"><div class="loading">Đang tải thông tin…</div></div>

    <form id="form" hidden novalidate>
      {% csrf_token %}

      <!-- 1. Anh CCCD -->
      <section class="card">
        <h2 class="sec-title"><span class="num">1</span>Ảnh Căn cước công dân</h2>
        <p class="sec-desc">Chụp rõ nét, thấy đủ 4 góc thẻ, không lóa sáng. <b>Mặt trước phải thấy rõ mã QR</b> ở góc trên bên phải: hệ thống sẽ đọc mã này để tự điền thông tin.</p>
        <div class="grid2">
          <div>
            <span class="lbl">Mặt trước (có mã QR)</span>
            <label class="drop" id="dropFront">
              <input type="file" accept="image/jpeg,image/png,image/webp,.jpg,.jpeg,.jfif,.png,.webp">
              <img alt="CCCD mặt trước">
              <span class="drop__empty"><span class="drop__icon">⬆</span><strong>Chọn ảnh hoặc kéo thả</strong>Mặt trước CCCD</span>
              <span class="drop__busy"><span class="spin"></span>Đang đọc mã QR…</span>
            </label>
            <div class="qr-msg" id="qrMsg"></div>
          </div>
          <div>
            <span class="lbl">Mặt sau</span>
            <label class="drop" id="dropBack">
              <input type="file" accept="image/jpeg,image/png,image/webp,.jpg,.jpeg,.jfif,.png,.webp">
              <img alt="CCCD mặt sau">
              <span class="drop__empty"><span class="drop__icon">⬆</span><strong>Chọn ảnh hoặc kéo thả</strong>Mặt sau CCCD</span>
            </label>
          </div>
        </div>
      </section>

      <!-- 2. Thong tin doc tu QR -->
      <section class="card">
        <h2 class="sec-title"><span class="num">2</span>Thông tin trên CCCD</h2>
        <p class="sec-desc">Được đọc tự động từ mã QR trên thẻ, bạn không cần nhập.</p>

        <div id="infoEmpty" class="info-empty">📄 Tải ảnh mặt trước CCCD ở bước 1, thông tin sẽ tự hiện ở đây.</div>

        <div id="infoCard" class="info-card" hidden>
          <div class="info-head">
            <strong>Thông tin đọc từ mã QR</strong>
            <span class="badge">🔒 Đã xác thực từ CCCD</span>
          </div>
          <dl class="info-grid">
            <dt>Họ và tên</dt><dd id="iName"></dd>
            <dt>Số CCCD</dt><dd id="iId"></dd>
            <dt>Ngày sinh</dt><dd id="iDob"></dd>
            <dt>Giới tính</dt><dd id="iGender"></dd>
          </dl>
          <p class="info-note">Họ tên này sẽ được in lên chứng chỉ. Nếu thông tin sai, hãy chụp lại mặt trước CCCD.</p>
        </div>

        <!-- Chi hien khi KHONG bat buoc QR va doc QR that bai -->
        <div id="manual" hidden>
          <div class="alert warn"><b>Không đọc được mã QR</b><p>Bạn có thể nhập tay. Hồ sơ sẽ được nhân viên đối chiếu kỹ.</p></div>
          <div class="field">
            <label for="full_name">Họ và tên (đúng như trên CCCD, có dấu)</label>
            <input type="text" id="full_name" placeholder="Ví dụ: Nguyễn Văn An" autocomplete="name">
          </div>
          <div class="grid2">
            <div class="field">
              <label for="id_number">Số CCCD</label>
              <input type="text" id="id_number" inputmode="numeric" maxlength="12" placeholder="12 chữ số">
            </div>
            <div class="field">
              <label for="dob">Ngày sinh</label>
              <input type="date" id="dob">
            </div>
          </div>
        </div>
      </section>

      <!-- 3. Thong tin lien he -->
      <section class="card">
        <h2 class="sec-title"><span class="num">3</span>Thông tin liên hệ</h2>
        <p class="sec-desc">Số điện thoại để CUSC liên hệ khi cần xác minh thêm hoặc báo kết quả hồ sơ. Đang ở nước ngoài? Bấm vào mã quốc gia để đổi.</p>
        <div class="phone-box">
          <label for="phone" class="lbl">Số điện thoại di động <span class="req">*</span></label>
          {{ phone_countries|json_script:"cusc-phone-countries" }}
          <div class="phone-input" id="phoneWrap">
            <button type="button" class="cc-btn" id="ccBtn" aria-haspopup="listbox" aria-expanded="false" title="Chọn quốc gia">
              <span class="cc-flag" id="ccFlag"></span><span id="ccDial">+84</span><span class="cc-caret">▾</span>
            </button>
            <input type="tel" id="phone" inputmode="tel" maxlength="20" placeholder="0912 345 678" autocomplete="tel-national">
            <span class="phone-state">✓</span>
            <div class="cc-panel" id="ccPanel" hidden>
              <input type="text" class="cc-search" id="ccSearch" placeholder="Tìm quốc gia hoặc mã, vd: Nhật, +81" autocomplete="off">
              <ul class="cc-list" id="ccList" role="listbox"></ul>
            </div>
          </div>
          <div class="phone-msg" id="phoneMsg">Nhập số di động 10 số, bắt đầu bằng 03, 05, 07, 08 hoặc 09.</div>
        </div>
        <p class="phone-note">🔒 Số điện thoại chỉ dùng cho việc xác thực danh tính, không hiển thị công khai.</p>
      </section>

      <!-- 3. Chan dung bang camera -->
      <section class="card">
        <h2 class="sec-title"><span class="num">4</span>Ảnh chân dung</h2>
        <p class="sec-desc">Chụp trực tiếp bằng camera để đối chiếu với ảnh trên CCCD.</p>
        <div class="cam" id="cam" data-mode="idle">
          <div class="cam__frame">
            <div class="cam__empty show-idle">
              <span class="ic">📷</span>
              <span>Camera chưa được bật</span>
              <button type="button" class="btn btn-primary" id="btnStart">Bật camera</button>
            </div>
            <video id="video" class="show-live" playsinline muted></video>
            <div class="cam__guide show-live"></div>
            <div class="cam__count show-live" id="count" hidden></div>
            <img id="photo" class="show-done" alt="Ảnh chân dung">
          </div>
          <div class="cam__bar">
            <button type="button" class="btn btn-accent btn-lg show-live" id="btnShoot">📸 Chụp ảnh</button>
            <button type="button" class="btn btn-outline show-done" id="btnRetake">Chụp lại</button>
          </div>
          <div class="cam-err" id="camErr"></div>
          <ul class="tips">
            <li>Nhìn thẳng vào camera, đặt khuôn mặt trong khung oval.</li>
            <li>Đủ ánh sáng, không ngồi ngược sáng.</li>
            <li>Không đeo kính râm, khẩu trang hoặc mũ.</li>
          </ul>
        </div>
      </section>

      <!-- 4. Xac nhan -->
      <section class="card">
        <h2 class="sec-title"><span class="num">5</span>Xác nhận và gửi</h2>
        <p class="sec-desc">Kiểm tra lại thông tin trước khi gửi.</p>
        <label class="consent">
          <input type="checkbox" id="consent">
          <span>Tôi xác nhận thông tin trên là đúng và đồng ý cho CUSC thu thập, xử lý ảnh CCCD và ảnh chân dung
          chỉ nhằm mục đích xác minh danh tính, theo Nghị định 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân.</span>
        </label>
        <div class="form-err" id="formErr"></div>
        <div class="submit-row">
          <button type="submit" class="btn btn-primary btn-lg" id="btnSubmit">Gửi hồ sơ xác thực</button>
        </div>
      </section>
    </form>

    <p class="note">🔒 Ảnh CCCD và chân dung được bảo mật, không công khai, chỉ bạn và nhân viên xét duyệt được xem.</p>
  </main>
  {% include "cusc_idv/_site_footer.html" %}

<script>
(function () {
  var API = '/api/cusc-idv/v1';
  var KHOA = new URLSearchParams(window.location.search).get('khoa') || '';
  var REQUIRE_QR = {{ require_qr|yesno:"true,false" }};
  var csrf = document.querySelector('[name=csrfmiddlewaretoken]').value;
  var $ = function (s) { return document.querySelector(s); };
  var files = { front: null, back: null, portrait: null };
  var info = null;        // thong tin doc tu QR
  var manual = false;     // dang nhap tay (chi khi khong bat buoc QR)
  var stream = null;
  var LABELS = { full_name: 'Họ tên', id_number: 'Số CCCD', date_of_birth: 'Ngày sinh',
    id_front: 'CCCD mặt trước', id_back: 'CCCD mặt sau', portrait: 'Ảnh chân dung', phone_number: 'Số điện thoại' };

  function esc(s) { var d = document.createElement('div'); d.textContent = s == null ? '' : s; return d.innerHTML; }
  function today() { return new Date().toISOString().slice(0, 10); }
  $('#dob').max = today();

  /* ---------- Ho so cua ban: thong tin + 3 anh (an san, bam "Hien anh" moi tai anh) ---------- */
  function hoSoHtml(s) {
    var a = s.anh || {};
    var row = function (k, v) { return v ? '<div><span>' + k + '</span><b>' + esc(v) + '</b></div>' : ''; };
    var h = '<section class="card" id="ho-so"><h2 class="sec-title">🗂 Hồ sơ của bạn</h2><div class="hs-info">' +
      row('Mã hồ sơ', s.ma_ho_so) + row('Trạng thái', s.status_display) + row('Họ tên trên CCCD', s.full_name) +
      row('Số CCCD', s.id_number) + row('Ngày sinh', s.date_of_birth) + row('Ngày gửi', s.created_at) +
      row('Thời điểm duyệt', s.reviewed_at) + '</div><div class="hs-imgs">';
    [['id_front', 'CCCD mặt trước'], ['id_back', 'CCCD mặt sau'], ['portrait', 'Ảnh chân dung']].forEach(function (it) {
      if (a[it[0]]) {
        h += '<figure><div class="hs-img" data-src="' + esc(a[it[0]]) + '"><span>🔒</span></div><figcaption>' +
          it[1] + '</figcaption></figure>';
      }
    });
    return h + '</div><div class="hs-act"><button type="button" class="btn" id="hsToggle">👁 Hiện ảnh</button></div>' +
      '<p class="hint" style="text-align:center">🔒 Chỉ bạn và nhân viên xét duyệt xem được các ảnh này. ' +
      'Ảnh không được lưu lại trên trình duyệt. Hãy bấm "Ẩn ảnh" khi dùng máy chung.</p></section>';
  }

  function bindHoSo() {
    var tg = document.getElementById('hsToggle');
    if (!tg) { return; }
    tg.addEventListener('click', function () {
      var on = tg.getAttribute('data-on') !== '1';
      Array.prototype.forEach.call(document.querySelectorAll('.hs-img'), function (box) {
        box.innerHTML = '';
        if (on) {
          var img = document.createElement('img');
          img.alt = ''; img.src = box.getAttribute('data-src');
          box.appendChild(img);
        } else {
          box.innerHTML = '<span>🔒</span>';
        }
      });
      tg.setAttribute('data-on', on ? '1' : '0');
      tg.textContent = on ? '🙈 Ẩn ảnh' : '👁 Hiện ảnh';
    });
    if (window.location.hash === '#ho-so') { document.getElementById('ho-so').scrollIntoView({ behavior: 'smooth' }); }
  }

  /* ---------- Trang thai ho so ---------- */
  function renderStatus(d) {
    var s = d.submission, html = '', showForm = false;
    if (d.verified) {
      html = '<div class="alert ok"><b>✅ Đã xác minh danh tính</b><p>Hồ sơ của <strong>' +
        esc(s ? s.full_name : d.username) + '</strong> đã được duyệt' +
        (s && s.reviewed_at ? ' lúc ' + esc(s.reviewed_at) : '') + '.' +
        (s && s.ma_ho_so ? ' Mã hồ sơ: <strong>' + esc(s.ma_ho_so) + '</strong>.' : '') + '</p>' +
        '<p style="margin-top:6px">Bạn <strong>không cần xác thực lại</strong>: các khóa học tiếp theo, khi đạt và bấm ' +
        '<strong>Cấp chứng chỉ</strong>, sẽ nhận chứng chỉ ngay.</p>' +
        '<p style="margin-top:10px"><a class="btn" href="{{ site.dashboard|escapejs }}">Về trang học viên</a></p></div>';
    } else if (!s) {
      showForm = true;
    } else if (s.status === 'pending') {
      html = '<div class="alert info"><b>⏳ Hồ sơ đang chờ duyệt</b><p>Mã hồ sơ <strong>' + esc(s.ma_ho_so || '') +
        '</strong> · Gửi lúc <strong>' + esc(s.created_at) +
        '</strong> · CCCD ' + esc(s.id_number) + '</p><p style="margin-top:4px;font-size:14px">' +
        'Nhân viên sẽ kiểm tra và cập nhật kết quả tại trang này.</p></div>';
    } else if (s.status === 'rejected') {
      html = '<div class="alert err"><b>❌ Hồ sơ chưa được chấp nhận</b><p>Mã hồ sơ <strong>' + esc(s.ma_ho_so || '') +
        '</strong></p><p><strong>Lý do:</strong> ' +
        esc(s.reject_reason || 'Thông tin chưa hợp lệ.') + '</p><p style="margin-top:4px;font-size:14px">' +
        'Vui lòng gửi lại hồ sơ bên dưới.</p></div>';
      showForm = true;
    } else if (s.status === 'approved') {
      // Da duyet nhung he thong bao chua xac minh -> xac minh da het han
      html = '<div class="alert warn"><b>⌛ Xác minh danh tính đã hết hạn</b><p>Lần xác minh trước được duyệt lúc ' +
        esc(s.reviewed_at || '') + '. Vui lòng xác thực lại để tiếp tục nhận chứng chỉ.</p></div>';
      showForm = true;
    }
    if (!KHOA && !d.verified && showForm) {
      var pre = $('#certNote');
      pre.hidden = false;
      pre.innerHTML = '<b>🪪 Xác thực trước khi học</b><p>Bạn có thể xác thực danh tính ngay bây giờ, chưa cần học xong. ' +
        'Chỉ cần làm <strong>1 lần</strong>: sau khi được duyệt, mọi khóa học đạt yêu cầu đều nhận chứng chỉ ngay khi bấm Cấp chứng chỉ.</p>';
    }
    if (KHOA) {
      var certUrl = '/api/cusc-idv/chung-chi/?khoa=' + encodeURIComponent(KHOA);
      var note = $('#certNote');
      note.hidden = false;
      note.innerHTML = d.verified
        ? '<b>🎓 Bạn đã xác thực danh tính</b><p>Bấm nút bên dưới để nhận chứng chỉ.</p>' +
          '<p style="margin-top:10px"><a class="btn btn-accent" href="' + certUrl + '">Nhận chứng chỉ</a></p>'
        : '<b>🎓 Xác thực danh tính để nhận chứng chỉ</b><p>Bạn đã đạt khóa học. Theo quy định, cần xác thực danh tính bằng CCCD ' +
          'trước khi được cấp chứng chỉ. Sau khi hồ sơ được duyệt, chứng chỉ sẽ được cấp tự động.</p>';
    }
    if (s) { html += hoSoHtml(s); }
    $('#status').innerHTML = html;
    bindHoSo();
    $('#form').hidden = !showForm;
  }

  function loadStatus() {
    return fetch(API + '/status/', { credentials: 'same-origin', headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json(); })
      .then(renderStatus)
      .catch(function () {
        $('#status').innerHTML = '<div class="alert err"><b>Không tải được thông tin</b><p>Vui lòng tải lại trang.</p></div>';
      });
  }

  /* ---------- Thong tin tu QR ---------- */
  function showInfo(d) {
    info = d; manual = false;
    $('#iName').textContent = d.full_name;
    $('#iId').textContent = d.id_number;
    $('#iDob').textContent = d.date_of_birth_display;
    $('#iGender').textContent = d.gender || '—';
    $('#infoEmpty').hidden = true;
    $('#manual').hidden = true;
    $('#infoCard').hidden = false;
  }

  function clearInfo(allowManual) {
    info = null;
    manual = !!allowManual;
    $('#infoCard').hidden = true;
    $('#manual').hidden = !manual;
    $('#infoEmpty').hidden = manual;
  }

  function setQrMsg(text, kind) {
    var m = $('#qrMsg');
    m.textContent = text || '';
    m.className = 'qr-msg' + (kind ? ' ' + kind : '');
  }

  function scanQr(file) {
    var zone = $('#dropFront');
    zone.classList.add('busy');
    setQrMsg('');
    clearInfo(false);
    var fd = new FormData();
    fd.append('image', file);
    return fetch(API + '/scan-qr/', {
      method: 'POST', body: fd, credentials: 'same-origin',
      headers: { 'X-CSRFToken': csrf, Accept: 'application/json' },
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (d) {
        if (r.ok) {
          showInfo(d);
          setQrMsg('✓ Đã đọc thông tin từ mã QR', 'ok');
        } else {
          setQrMsg(d.detail || 'Không đọc được mã QR.', 'err');
          clearInfo(!REQUIRE_QR);
        }
      });
    }).catch(function () {
      setQrMsg('Không kết nối được máy chủ, vui lòng thử lại.', 'err');
    }).then(function () {
      zone.classList.remove('busy');
    });
  }

  /* ---------- Tai anh CCCD ---------- */
  function bindDrop(id, key, onPicked) {
    var zone = $('#' + id), input = zone.querySelector('input'), img = zone.querySelector('img');
    function pick(f) {
      if (!f) return;
      if (!/^image\/(jpeg|pjpeg|png|webp)$/.test(f.type) && !/\.(jpe?g|jfif|png|webp)$/i.test(f.name)) { showErr('Chỉ nhận ảnh JPG, PNG hoặc WEBP. Ảnh iPhone (HEIC) cần đổi sang JPG trước.'); return; }
      if (f.size > 5 * 1024 * 1024) { showErr('Ảnh tối đa 5MB.'); return; }
      hideErr();
      files[key] = f;
      img.src = URL.createObjectURL(f);
      zone.classList.add('has-img');
      if (onPicked) onPicked(f);
    }
    input.addEventListener('change', function (e) { pick(e.target.files[0]); e.target.value = ''; });
    zone.addEventListener('dragover', function (e) { e.preventDefault(); zone.classList.add('drag'); });
    zone.addEventListener('dragleave', function () { zone.classList.remove('drag'); });
    zone.addEventListener('drop', function (e) {
      e.preventDefault(); zone.classList.remove('drag'); pick(e.dataTransfer.files[0]);
    });
  }
  bindDrop('dropFront', 'front', scanQr);
  bindDrop('dropBack', 'back');

  $('#id_number').addEventListener('input', function (e) {
    e.target.value = e.target.value.replace(/\D/g, '').slice(0, 12);
  });

  /* ---------- So dien thoai (nhieu quoc gia) ---------- */
  var CCS = JSON.parse(document.getElementById('cusc-phone-countries').textContent);
  var vnFirst = CCS.shift();
  CCS.sort(function (a, b) { return a.name.localeCompare(b.name, 'vi'); });
  CCS.unshift(vnFirst);
  var cc = vnFirst;
  /* Co cac nuoc: bo flag-icons (giay phep MIT), tai qua CDN jsDelivr. Mat mang -> hien ma VN, JP... */
  var FLAG_CDN = 'https://cdn.jsdelivr.net/npm/flag-icons@7.2.3/flags/4x3/';
  function flagHtml(c) {
    return '<span class="cc-flag"><img src="' + FLAG_CDN + c.iso.toLowerCase() + '.svg" alt="' + c.iso + '" loading="lazy"'
      + ' onerror="this.parentNode.classList.add(\'txt\');this.parentNode.textContent=\'' + c.iso + '\'"></span>';
  }
  function fold(t) { return t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/gi, 'd').toLowerCase(); }
  function rawDigits() { return $('#phone').value.replace(/[\s.\-()]/g, ''); }
  function nsn() { var d = rawDigits(); return cc.iso === 'IT' ? d : d.replace(/^0/, ''); }
  function phoneE164() { return '+' + cc.dial + nsn(); }
  function phoneValid() {
    var n = nsn();
    return /^\d+$/.test(n) && cc.len.indexOf(n.length) >= 0 && (!cc.mobile || new RegExp('^' + cc.mobile + '$').test(n));
  }
  function setCountry(c, focus) {
    cc = c;
    $('#ccFlag').outerHTML = flagHtml(c).replace('class="cc-flag', 'id="ccFlag" class="cc-flag');
    $('#ccDial').textContent = '+' + c.dial;
    $('#phone').placeholder = c.iso === 'VN' ? '0912 345 678' : c.ex;
    phoneCheck();
    if (focus) $('#phone').focus();
  }
  function phoneCheck() {
    var wrap = $('#phoneWrap'), msg = $('#phoneMsg'), d = rawDigits(), n = nsn();
    var max = Math.max.apply(null, cc.len) + (d.length > n.length ? 1 : 0);
    wrap.classList.remove('ok', 'err'); msg.classList.remove('ok', 'err');
    if (!d) {
      msg.textContent = cc.iso === 'VN' ? 'Nhập số di động 10 số, bắt đầu bằng 03, 05, 07, 08 hoặc 09.'
        : 'Nhập số di động tại ' + cc.name + ', ví dụ: +' + cc.dial + ' ' + cc.ex + '.';
      return;
    }
    if (phoneValid()) { wrap.classList.add('ok'); msg.classList.add('ok'); msg.textContent = 'Số điện thoại hợp lệ: ' + phoneE164(); }
    else if (d.length >= max || (cc.iso === 'VN' && n.length && !/^[35789]/.test(n))) {
      wrap.classList.add('err'); msg.classList.add('err');
      msg.textContent = 'Số điện thoại không hợp lệ cho ' + cc.name + ', vui lòng kiểm tra lại.';
    }
    else { msg.textContent = 'Đang nhập… (' + d.length + '/' + max + ' số)'; }
  }
  $('#phone').addEventListener('input', function (e) {
    var v = e.target.value.replace(/[^\d+\s.\-()]/g, '');
    var m = v.replace(/[\s.\-()]/g, '').match(/^(?:\+|00)(\d+)/);
    if (m) {   /* go +81..., 0081... -> tu doi quoc gia */
      var hit = null;
      if (m[1].indexOf(cc.dial) === 0) hit = cc;
      else CCS.forEach(function (c) { if (!hit && m[1].indexOf(c.dial) === 0) hit = c; });
      if (hit) { v = m[1].slice(hit.dial.length); e.target.value = v; setCountry(hit); return; }
    }
    e.target.value = v;
    phoneCheck();
  });
  var ccIdx = -1, ccShown = [];
  function renderCC(q) {
    var f = fold(q.trim()).replace(/^\+/, '');
    ccShown = CCS.filter(function (c) {   /* khop dau tu: 'nh' -> Nhat Ban; '81' -> +81 */
      var n = fold(c.name);
      return !f || n.indexOf(f) === 0 || n.indexOf(' ' + f) >= 0 || c.iso.toLowerCase() === f || c.dial.indexOf(f) === 0;
    });
    if (f) ccShown.sort(function (a, b) { return (fold(a.name).indexOf(f) === 0 ? 0 : 1) - (fold(b.name).indexOf(f) === 0 ? 0 : 1); });
    ccIdx = ccShown.indexOf(cc); if (ccIdx < 0) ccIdx = ccShown.length ? 0 : -1;
    $('#ccList').innerHTML = ccShown.length ? ccShown.map(function (c, i) {
      return '<li class="cc-item' + (c === cc ? ' sel' : '') + (i === ccIdx ? ' active' : '') + '" role="option" data-i="' + i + '">'
        + flagHtml(c) + '<span class="cc-name">' + c.name + '</span><span class="cc-code">+' + c.dial + '</span></li>';
    }).join('') : '<li class="cc-empty">Không tìm thấy quốc gia phù hợp.</li>';
    var a = $('#ccList .active'); if (a) a.scrollIntoView({ block: 'nearest' });
  }
  function openCC(open) {
    $('#ccPanel').hidden = !open; $('#ccBtn').setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) { $('#ccSearch').value = ''; renderCC(''); $('#ccSearch').focus(); }
  }
  $('#ccBtn').addEventListener('click', function () { openCC($('#ccPanel').hidden); });
  $('#ccSearch').addEventListener('input', function (e) { renderCC(e.target.value); });
  $('#ccSearch').addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); if (!ccShown.length) return;
      ccIdx = (ccIdx + (e.key === 'ArrowDown' ? 1 : -1) + ccShown.length) % ccShown.length;
      [].forEach.call(document.querySelectorAll('#ccList .cc-item'), function (li, i) { li.classList.toggle('active', i === ccIdx); });
      var a = $('#ccList .active'); if (a) a.scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter') {
      e.preventDefault(); if (ccIdx >= 0) { openCC(false); setCountry(ccShown[ccIdx], true); }
    } else if (e.key === 'Escape') { openCC(false); $('#ccBtn').focus(); }
  });
  $('#ccList').addEventListener('click', function (e) {
    var li = e.target.closest('.cc-item'); if (!li) return;
    openCC(false); setCountry(ccShown[+li.getAttribute('data-i')], true);
  });
  document.addEventListener('click', function (e) {
    if (!$('#ccPanel').hidden && !e.target.closest('#ccPanel') && !e.target.closest('#ccBtn')) openCC(false);
  });
  setCountry(cc);

  /* ---------- Camera ---------- */
  function setCam(mode) { $('#cam').dataset.mode = mode; }
  function stopCam() { if (stream) { stream.getTracks().forEach(function (t) { t.stop(); }); stream = null; } }

  function startCam() {
    $('#camErr').textContent = '';
    if (!window.isSecureContext || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      $('#camErr').textContent = 'Trình duyệt chặn camera vì trang chưa chạy HTTPS. Vui lòng liên hệ quản trị viên.';
      return;
    }
    navigator.mediaDevices.getUserMedia({
      video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 960 } }, audio: false,
    }).then(function (s) {
      stream = s;
      var v = $('#video');
      v.srcObject = s;
      v.play();
      setCam('live');
    }).catch(function (e) {
      var msg = 'Không mở được camera. Camera có thể đang được ứng dụng khác sử dụng.';
      if (e.name === 'NotAllowedError') msg = 'Bạn đã từ chối quyền camera. Bấm biểu tượng ổ khóa trên thanh địa chỉ, cho phép Camera rồi thử lại.';
      if (e.name === 'NotFoundError') msg = 'Không tìm thấy camera trên thiết bị này.';
      $('#camErr').textContent = msg;
    });
  }

  function shoot() {
    var n = 3, c = $('#count'), btn = $('#btnShoot');
    btn.disabled = true; btn.textContent = 'Giữ yên…';
    c.textContent = n; c.hidden = false;
    var t = setInterval(function () {
      n -= 1;
      if (n > 0) { c.textContent = n; return; }
      clearInterval(t);
      c.hidden = true;
      var v = $('#video'), cv = document.createElement('canvas');
      cv.width = v.videoWidth; cv.height = v.videoHeight;
      cv.getContext('2d').drawImage(v, 0, 0);
      cv.toBlob(function (b) {
        files.portrait = new File([b], 'chan-dung.jpg', { type: 'image/jpeg' });
        $('#photo').src = URL.createObjectURL(b);
        stopCam();
        setCam('done');
        btn.disabled = false; btn.textContent = '📸 Chụp ảnh';
      }, 'image/jpeg', 0.92);
    }, 1000);
  }

  $('#btnStart').addEventListener('click', startCam);
  $('#btnShoot').addEventListener('click', shoot);
  $('#btnRetake').addEventListener('click', function () { files.portrait = null; startCam(); });
  window.addEventListener('beforeunload', stopCam);

  /* ---------- Gui ho so ---------- */
  function showErr(m) { var e = $('#formErr'); e.textContent = m; e.style.display = 'block'; }
  function hideErr() { $('#formErr').style.display = 'none'; }

  function collect() {
    if (info) return { full_name: info.full_name, id_number: info.id_number, date_of_birth: info.date_of_birth };
    return { full_name: $('#full_name').value.trim(), id_number: $('#id_number').value, date_of_birth: $('#dob').value };
  }

  function validate(v) {
    if (!files.front) return 'Vui lòng tải ảnh mặt trước CCCD.';
    if (!files.back) return 'Vui lòng tải ảnh mặt sau CCCD.';
    if (!info && !manual) return 'Chưa đọc được thông tin từ mã QR. Vui lòng chụp lại mặt trước CCCD rõ hơn.';
    if (manual) {
      if (v.full_name.split(/\s+/).length < 2) return 'Vui lòng nhập đầy đủ họ và tên như trên CCCD.';
      if (!/^\d{12}$/.test(v.id_number)) return 'Số CCCD phải gồm đúng 12 chữ số.';
      if (!v.date_of_birth || v.date_of_birth > today()) return 'Ngày sinh không hợp lệ.';
    }
    if (!phoneValid()) return 'Vui lòng nhập số điện thoại hợp lệ cho quốc gia ' + cc.name + ' (ví dụ: +' + cc.dial + ' ' + cc.ex + ').';
    if (!files.portrait) return 'Vui lòng chụp ảnh chân dung bằng camera.';
    if (!$('#consent').checked) return 'Bạn cần đồng ý cho phép xử lý dữ liệu cá nhân.';
    return '';
  }

  function parseErr(d) {
    if (!d) return 'Không gửi được hồ sơ, vui lòng thử lại.';
    if (d.detail) return d.detail;
    return Object.keys(d).map(function (k) { return (LABELS[k] || k) + ': ' + [].concat(d[k]).join(' '); }).join(' · ');
  }

  $('#form').addEventListener('submit', function (e) {
    e.preventDefault();
    var v = collect();
    var msg = validate(v);
    if (msg) { showErr(msg); return; }
    hideErr();
    var fd = new FormData();
    fd.append('full_name', v.full_name);
    fd.append('id_number', v.id_number);
    fd.append('date_of_birth', v.date_of_birth);
    fd.append('phone_number', phoneE164());
    fd.append('id_front', files.front);
    fd.append('id_back', files.back);
    fd.append('portrait', files.portrait);

    var btn = $('#btnSubmit');
    btn.disabled = true; btn.textContent = 'Đang gửi…';
    fetch(API + '/submit/', {
      method: 'POST', body: fd, credentials: 'same-origin',
      headers: { 'X-CSRFToken': csrf, Accept: 'application/json' },
    }).then(function (r) {
      return r.json().catch(function () { return null; }).then(function (d) {
        if (!r.ok) { showErr(parseErr(d)); return; }
        return loadStatus().then(function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
      });
    }).catch(function () {
      showErr('Không kết nối được máy chủ, vui lòng thử lại.');
    }).then(function () {
      btn.disabled = false; btn.textContent = 'Gửi hồ sơ xác thực';
    });
  });

  loadStatus();
})();
</script>
</body>
</html>
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.35. Tạo file `cusc_idv/templates/cusc_idv/cert_request.html`

**Mục đích:** Giao diện trang Cấp chứng chỉ, màn hình chúc mừng (pháo giấy lần đầu).

```bash
cat > ~/cusc-idv/cusc_idv/templates/cusc_idv/cert_request.html << 'CUSC_EOF'
<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cấp chứng chỉ | CUSC</title>
<style>
  :root { --c-primary: #0A3055; --c-accent: #9D0054; --c-bg: #f4f6f9; --c-card: #fff; --c-text: #1f2933;
          --c-muted: #6b7280; --c-line: #e3e7ee; --radius: 14px; }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--c-bg); color: var(--c-text);
         font-family: "Inter", "Segoe UI", Roboto, Arial, sans-serif; font-size: 15px; line-height: 1.55; }
  .topbar { background: var(--c-primary); color: #fff; }
  .topbar__in { max-width: 760px; margin: 0 auto; padding: 14px 20px; display: flex; align-items: center;
                justify-content: space-between; gap: 12px; flex-wrap: wrap; }
  .brand { font-weight: 700; } .brand span { opacity: .7; font-weight: 400; margin-left: 6px; }
  .topbar a { color: #fff; opacity: .85; text-decoration: none; font-size: 14px; }
  .wrap { max-width: 760px; margin: 0 auto; padding: 28px 20px 48px; }
  h1 { margin: 0 0 4px; font-size: 26px; color: var(--c-primary); }
  .sub { margin: 0 0 20px; color: var(--c-muted); }
  .card { background: var(--c-card); border: 1px solid var(--c-line); border-radius: var(--radius);
          box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 8px 24px rgba(16,24,40,.05); padding: 26px; text-align: center; }
  .ic { font-size: 48px; line-height: 1; }
  .card h2 { margin: 12px 0 6px; font-size: 20px; }
  .card p { margin: 0 0 6px; color: var(--c-muted); }
  .grade { display: inline-block; margin: 10px 0 4px; padding: 6px 14px; border-radius: 999px;
           background: #eef4fb; color: var(--c-primary); font-weight: 700; }
  .btns { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; margin-top: 18px; }
  .btn { display: inline-flex; align-items: center; gap: 8px; padding: 11px 20px; font-size: 15px; font-weight: 600;
         border-radius: 10px; border: 2px solid var(--c-primary); text-decoration: none; background: #fff; color: var(--c-primary); }
  .btn-primary { background: var(--c-primary); color: #fff; }
  .btn-accent { background: var(--c-accent); border-color: var(--c-accent); color: #fff; }
  button.btn { cursor: pointer; font-family: inherit; }
  .congrats h2 { font-size: 24px; color: var(--c-primary); }
  .congrats__lead { font-size: 16px; color: var(--c-text) !important; }
  .congrats__wish { margin-top: 16px !important; font-weight: 600; color: var(--c-accent) !important; }
</style>
</head>
<body>
  {% if name %}{% include "cusc_idv/_site_header.html" with band_title="Cấp chứng chỉ" band_text="Khóa học: "|add:name %}
  {% else %}{% include "cusc_idv/_site_header.html" with band_title="Cấp chứng chỉ" %}{% endif %}
  <main class="wrap">

    <div class="card">
    {% if state == "bad_course" %}
      <div class="ic">⚠️</div><h2>Không xác định được khóa học</h2>
      <p>Đường dẫn cấp chứng chỉ không hợp lệ. Vui lòng bấm nút Cấp chứng chỉ trong khóa học.</p>
      <div class="btns"><a class="btn" href="{{ site.dashboard }}">Về trang học viên</a></div>

    {% elif state == "not_enrolled" %}
      <div class="ic">📚</div><h2>Bạn chưa ghi danh khóa học này</h2>
      <p>Hãy ghi danh và hoàn thành khóa học trước khi yêu cầu cấp chứng chỉ.</p>
      <div class="btns"><a class="btn" href="{{ site.dashboard }}">Về trang học viên</a></div>

    {% elif state == "not_passed" %}
      <div class="ic">📝</div><h2>Bạn chưa đạt điểm để nhận chứng chỉ</h2>
      <div class="grade">Điểm hiện tại: {{ percent }}%</div>
      <p>Hãy hoàn thành thêm các bài có chấm điểm, sau đó bấm lại nút Cấp chứng chỉ.</p>
      <div class="btns"><a class="btn btn-primary" href="{{ course_url }}">Xem tiến độ khóa học</a></div>

    {% elif state == "issued" %}
      <div class="congrats">
        <div class="ic">🎉</div>
        <h2>Chúc mừng {{ congrats_name }}!</h2>
        <p class="congrats__lead">Bạn đã hoàn thành khóa học <b>{{ name }}</b> và được cấp chứng chỉ.</p>
        <div class="grade">Điểm: {{ percent }}%</div>
        <p>Chứng chỉ ghi họ tên đã xác thực theo CCCD và có mã QR để kiểm tra tính xác thực.</p>
        <div class="btns">
          {% if cert.url %}<a class="btn btn-accent" href="{{ cert.url }}" target="_blank" rel="noopener">🎓 Xem chứng chỉ</a>
          <button class="btn" type="button" id="copyCert" data-url="{{ cert.url }}">🔗 Sao chép link chia sẻ</button>{% endif %}
          <a class="btn" href="{{ course_url }}">Về khóa học</a>
        </div>
        <p class="congrats__wish">Chúc bạn tiếp tục gặt hái nhiều thành công!</p>
      </div>

    {% elif state == "processing" %}
      <div class="ic">⏳</div><h2>Đã ghi nhận yêu cầu cấp chứng chỉ</h2>
      <div class="grade">Điểm: {{ percent }}% · Đã xác thực danh tính{% if verified_name %}: {{ verified_name }}{% endif %}</div>
      <p>Hệ thống đang cấp chứng chỉ cho bạn. Chứng chỉ sẽ hiện trong tab Tiến độ của khóa học và trên trang học viên.</p>
      <p style="font-size:13px">Nếu sau vài phút vẫn chưa có, có thể khóa học chưa được CUSC kích hoạt mẫu chứng chỉ, vui lòng liên hệ CUSC.</p>
      <div class="btns">
        <a class="btn btn-primary" href="?khoa={{ course_key|urlencode }}">Kiểm tra lại</a>
        <a class="btn" href="{{ course_url }}">Về khóa học</a>
      </div>
    {% endif %}
    </div>
  </main>
  {% include "cusc_idv/_site_footer.html" %}
{% if state == "issued" %}
<script>
(function () {
  var b = document.getElementById('copyCert');
  if (b) b.addEventListener('click', function () {
    var url = new URL(b.getAttribute('data-url'), window.location.href).href;
    var done = function () { b.textContent = '✅ Đã sao chép link'; };
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(url).then(done); }
    else { var t = document.createElement('textarea'); t.value = url; document.body.appendChild(t); t.select();
           try { document.execCommand('copy'); done(); } catch (e) { window.prompt('Link chứng chỉ:', url); } t.remove(); }
  });
  {% if congrats_first %}
  /* Phao giay chuc mung - chi hien LAN DAU xem sau khi duoc cap */
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var cv = document.createElement('canvas'), ctx = cv.getContext('2d');
  cv.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:100';
  document.body.appendChild(cv);
  var W, H, colors = ['#9D0054', '#0b4f9c', '#16b37b', '#f5b301', '#0e7fa3', '#ef4444'], ps = [];
  function size() { W = cv.width = window.innerWidth; H = cv.height = window.innerHeight; }
  size(); window.addEventListener('resize', size);
  for (var i = 0; i < 180; i++) ps.push({ x: Math.random() * W, y: -20 - Math.random() * H * 0.6,
    w: 6 + Math.random() * 6, h: 8 + Math.random() * 8, vy: 2 + Math.random() * 3.5, vx: -1.5 + Math.random() * 3,
    r: Math.random() * Math.PI, vr: -0.2 + Math.random() * 0.4, c: colors[i % colors.length] });
  var start = performance.now();
  (function tick(t) {
    ctx.clearRect(0, 0, W, H);
    var alive = false;
    ps.forEach(function (p) {
      p.x += p.vx; p.y += p.vy; p.r += p.vr;
      if (p.y < H + 20) alive = true;
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.r); ctx.fillStyle = p.c;
      ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h); ctx.restore();
    });
    if (alive && t - start < 7000) requestAnimationFrame(tick); else cv.remove();
  })(start);
  {% endif %}
})();
</script>
{% endif %}
</body>
</html>
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.36. Tạo file `trien-khai/mfe/CuscIdvCard.js`

**Mục đích:** Khung "Xác thực danh tính" gắn vào trang Hồ sơ / Tài khoản (Phần 7).

```bash
cat > ~/cusc-idv/trien-khai/mfe/CuscIdvCard.js << 'CUSC_EOF'
/*
 * CUSC - Khung "Xac thuc danh tinh (CCCD)" tren trang Ho so (Profile MFE) va trang Tai khoan (Account MFE).
 *
 * - Khong sua giao dien goc cua MFE: chi duoc import 1 dong trong src/index.jsx,
 *   tu chen 1 khung vao trang, o DUOI CUNG phan "Profile information" / "Account information".
 * - Chi hien tren ho so CUA CHINH hoc vien dang dang nhap.
 * - Trang thai lay tu API cua plugin cusc-idv: GET <LMS>/api/cusc-idv/v1/status/
 *     da xac thuc  -> "Da xac thuc", khong co nut gui lai (khong can xac thuc nua)
 *     dang cho     -> "Ho so dang cho duyet"
 *     tu choi      -> ly do + nut "Gui lai"
 *     chua co      -> nut "Xac thuc ngay" (xac thuc truoc khi hoc cung duoc)
 */
import { APP_READY, getConfig, subscribe } from '@edx/frontend-platform';
import { getAuthenticatedHttpClient, getAuthenticatedUser } from '@edx/frontend-platform/auth';

const CARD_ID = 'cusc-idv-card';
// Chen khung o duoi cung phan co tieu de tim thay dau tien (theo thu tu uu tien)
const ANCHORS = [
  /^(profile information|thông tin hồ sơ|thông tin cá nhân)$/i,
  /^(account information|thông tin tài khoản)$/i,
  /^(account settings|cài đặt tài khoản)$/i,
];

let data = null;
let loading = false;
let failedAt = 0;          // loi tai trang thai: thu lai sau 15 giay (khong bo cuoc vinh vien)
let routeSince = Date.now();
let lastPath = '';

function currentUser() {
  try { return getAuthenticatedUser(); } catch (e) { return null; }
}

function isOwnPage(user) {
  const path = window.location.pathname;
  const m = path.match(/\/u\/([^/]+)\/?$/);
  if (m) { return decodeURIComponent(m[1]).toLowerCase() === String(user.username).toLowerCase(); }
  return /\/account\/?$/.test(path);
}

// Phan tu dang HIEN tren man hinh (trang Ho so co the ve 2 bo giao dien: man hinh rong / hep, an 1 bo)
function isVisible(node) {
  return !!(node && node.isConnected && node.getClientRects().length > 0);
}

function el(tag, style, text) {
  const e = document.createElement(tag);
  if (style) { e.style.cssText = style; }
  if (text != null) { e.textContent = text; }
  return e;
}

const BTN = 'display:inline-block;padding:10px 18px;border-radius:8px;font-weight:600;font-size:15px;'
  + 'text-decoration:none;';

function buildCard(d) {
  const verifyUrl = `${getConfig().LMS_BASE_URL}/api/cusc-idv/xac-thuc/`;
  const s = d.submission;
  let tone; let badge; let title; let lines = []; let button = null;

  if (d.verified) {
    tone = ['#ecfdf3', '#a7f3c5', '#14532d']; badge = '✅ Đã xác thực'; title = 'Bạn đã xác thực danh tính';
    if (s) {
      lines.push(`${s.ma_ho_so ? `Mã hồ sơ: ${s.ma_ho_so} · ` : ''}Họ tên trên CCCD: ${s.full_name}`);
      lines.push(`Số CCCD: ${s.id_number}${s.reviewed_at ? ` · Duyệt lúc: ${s.reviewed_at}` : ''}`);
    }
    lines.push('Không cần xác thực lại: các khóa học tiếp theo, khi đạt và bấm Cấp chứng chỉ, bạn nhận chứng chỉ ngay.');
    button = { text: 'Xem chi tiết', url: `${verifyUrl}#ho-so`, solid: false };
  } else if (s && s.status === 'pending') {
    tone = ['#eef4fb', '#c4d7ee', '#0a3055']; badge = '⏳ Đang chờ duyệt'; title = 'Hồ sơ xác thực đang chờ duyệt';
    lines.push(`${s.ma_ho_so ? `Mã hồ sơ: ${s.ma_ho_so} · ` : ''}Gửi lúc: ${s.created_at} · CCCD ${s.id_number}`);
    lines.push('Nhân viên CUSC sẽ kiểm tra và cập nhật kết quả.');
    button = { text: 'Xem hồ sơ', url: `${verifyUrl}#ho-so`, solid: false };
  } else if (s && s.status === 'rejected') {
    tone = ['#fef2f2', '#fecaca', '#7f1d1d']; badge = '❌ Chưa được chấp nhận'; title = 'Hồ sơ xác thực chưa được chấp nhận';
    lines.push(`${s.ma_ho_so ? `Mã hồ sơ: ${s.ma_ho_so} · ` : ''}Lý do: ${s.reject_reason || 'Thông tin chưa hợp lệ.'}`);
    button = { text: 'Gửi lại hồ sơ', url: verifyUrl, solid: true };
  } else {
    tone = ['#fffbeb', '#fde68a', '#78350f']; badge = '🪪 Chưa xác thực'; title = 'Xác thực danh tính bằng CCCD';
    lines.push('Cần xác thực để được cấp chứng chỉ. Bạn có thể xác thực ngay bây giờ, trước khi học.');
    lines.push('Chỉ cần làm 1 lần cho mọi khóa học, khoảng 3 phút.');
    button = { text: 'Xác thực ngay', url: verifyUrl, solid: true };
  }

  const card = el('section', 'background:#fff;border:1px solid #e5e7eb;border-radius:10px;'
    + 'box-shadow:0 1px 2px rgba(16,24,40,.05);padding:20px 22px;margin:0 0 24px;'
    + 'font-family:inherit;color:#1f2933;text-align:left;');
  card.id = CARD_ID;
  const head = el('div', 'display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:8px;');
  head.appendChild(el('h3', 'margin:0;font-size:18px;font-weight:700;color:#0b3d91;', title));
  head.appendChild(el('span', `display:inline-block;padding:4px 12px;border-radius:999px;font-size:13px;font-weight:600;background:${tone[0]};border:1px solid ${tone[1]};color:${tone[2]};`, badge));
  card.appendChild(head);
  lines.forEach((t) => card.appendChild(el('p', 'margin:4px 0;font-size:14.5px;color:#4b5563;', t)));
  if (button) {
    const a = el('a', button.solid
      ? `${BTN}background:#9D0054;color:#fff;border:2px solid #9D0054;margin-top:12px;`
      : `${BTN}background:#fff;color:#0b3d91;border:2px solid #0b3d91;margin-top:12px;`, button.text);
    a.href = button.url;
    card.appendChild(a);
  }
  return card;
}

function findAnchor() {
  // Tim chu "Profile information" (the bat ky: h2, div, span...), lay khoi bao ngoai lon nhat chi chua dong chu do
  for (let k = 0; k < ANCHORS.length; k += 1) {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node = walker.nextNode();
    while (node) {
      const text = (node.nodeValue || '').trim();
      if (text && ANCHORS[k].test(text) && isVisible(node.parentElement)
          && !node.parentElement.closest(`#${CARD_ID}`)) {
        let el = node.parentElement;
        while (el.parentElement && el.parentElement !== document.body
               && (el.parentElement.textContent || '').trim() === text) {
          el = el.parentElement;
        }
        return el;
      }
      node = walker.nextNode();
    }
  }
  return null;
}

function insertCard(card) {
  // Dat khung o DUOI CUNG phan "Profile information" (sau cac o thong tin), cung be rong voi cac o
  const anchor = findAnchor();
  if (anchor && anchor.parentNode) {
    card.style.marginTop = '28px';
    anchor.parentNode.appendChild(card);
    return true;
  }
  if (Date.now() - routeSince < 10000) { return false; }   // trang chua hien xong: doi them
  const main = document.querySelector('main, [role="main"], #main-content');
  if (main) { main.appendChild(card); return true; }       // khong tim thay: dat cuoi trang
  return false;
}

function check() {
  if (window.location.pathname !== lastPath) { lastPath = window.location.pathname; routeSince = Date.now(); }
  const user = currentUser();
  const existing = document.getElementById(CARD_ID);
  if (!user || !isOwnPage(user)) { if (existing) { existing.remove(); } return; }
  if (existing && isVisible(existing)) { return; }       // dang hien dung cho
  if (existing) { existing.remove(); }                    // nam trong phan dang bi an -> dat lai
  if (!data) {
    if (loading || Date.now() - failedAt < 15000) { return; }
    loading = true;
    getAuthenticatedHttpClient()
      .get(`${getConfig().LMS_BASE_URL}/api/cusc-idv/v1/status/`)
      .then(({ data: d }) => { data = d; })
      .catch((err) => { failedAt = Date.now(); console.warn('CUSC IDV: khong tai duoc trang thai xac thuc, thu lai sau 15 giay', err); }) // eslint-disable-line no-console
      .finally(() => { loading = false; check(); });
    return;
  }
  insertCard(buildCard(data));
}

let queued = false;
function schedule() {
  if (queued) { return; }
  queued = true;
  window.requestAnimationFrame(() => { queued = false; check(); });
}

subscribe(APP_READY, () => {
  new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
  window.addEventListener('resize', schedule);
  setInterval(schedule, 1000);
  schedule();
});
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.37. Tạo file `trien-khai/mfe/patch_mfe_idv.py`

**Mục đích:** Lệnh gắn khung trên vào MFE (Phần 7).

```bash
cat > ~/cusc-idv/trien-khai/mfe/patch_mfe_idv.py << 'CUSC_EOF'
"""Gan khung "Xac thuc danh tinh" vao trang Ho so (Profile MFE) va Tai khoan (Account MFE).

Chay tren may ao:  python3 ~/cusc-idv/trien-khai/mfe/patch_mfe_idv.py
- Chi sua MFE dang duoc mount (chay che do dev tu ~/micro-frontend).
- Chep CuscIdvCard.js vao src/cusc-idv/ cua MFE, them 1 dong import vao src/index.jsx.
- Sao luu src/index.jsx -> src/index.jsx.bak-cusc-idv-card (chi lan dau). Chay lai nhieu lan khong sao.
"""
import shutil
import subprocess
from pathlib import Path

HOME = Path.home()
SRC = Path(__file__).resolve().parent / "CuscIdvCard.js"
LINE = "import './cusc-idv/CuscIdvCard'; // CUSC: khung Xac thuc danh tinh (CCCD)\n"
APPS = [("profile", "frontend-app-profile"), ("account", "frontend-app-account")]

try:
    mounts = subprocess.run(["tutor", "mounts", "list"], capture_output=True, text=True, check=False).stdout
except FileNotFoundError:
    mounts = ""

done = []
for service, folder in APPS:
    app = HOME / "micro-frontend" / folder
    index = app / "src" / "index.jsx"
    if not index.is_file():
        print(f"BO QUA | {folder}: khong co {index}")
        continue
    if folder not in mounts:
        print(f"BO QUA | {folder}: chua mount (tutor mounts list) nen sua code khong co tac dung")
        continue
    dest = app / "src" / "cusc-idv"
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, dest / "CuscIdvCard.js")
    text = index.read_text(encoding="utf-8")
    if "cusc-idv/CuscIdvCard" in text:
        print(f"DA CO  | {folder}: index.jsx da co dong import (da cap nhat CuscIdvCard.js)")
        done.append(service)
        continue
    backup = index.with_name("index.jsx.bak-cusc-idv-card")
    if not backup.exists():
        shutil.copyfile(index, backup)
    lines = text.splitlines(keepends=True)
    last, inside = None, False
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("import ") or s.startswith("import{"):
            inside = True
        if inside and s.endswith(";"):
            last, inside = i, False
    pos = 0 if last is None else last + 1
    lines.insert(pos, LINE)
    index.write_text("".join(lines), encoding="utf-8")
    print(f"OK     | {folder}: them import o dong {pos + 1}, sao luu {backup.name}")
    done.append(service)

if done:
    print("TIEP THEO: tutor dev restart " + " ".join(done))
else:
    print("KHONG SUA MFE NAO")
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 3.38. Kiểm tra đủ và đúng 40 file

**Mục đích:** Đối chiếu từng file với bản đang chạy bằng md5.

```bash
cd ~/cusc-idv && md5sum -c << 'CUSC_EOF'
d41d8cd98f00b204e9800998ecf8427e  cusc_idv/__init__.py
b3f1a683bcb3445672fb6fd44e365938  cusc_idv/admin.py
cd97da9dff753670ea329802d74534ad  cusc_idv/apps.py
6070d7d61d0badbd15dba6ce985bacfb  cusc_idv/congrats.py
81568c810c7056778aa74d38a197f400  cusc_idv/filters.py
d41d8cd98f00b204e9800998ecf8427e  cusc_idv/management/__init__.py
d41d8cd98f00b204e9800998ecf8427e  cusc_idv/management/commands/__init__.py
20adff1bd05550c1e4aeeb8bc7dc705a  cusc_idv/management/commands/cusc_idv_doi_ten_anh.py
cc148589740eb520ce04e743e9a75d5f  cusc_idv/management/commands/cusc_idv_giaovu.py
8eaaf490f9309f5132dd9dd559fac424  cusc_idv/middleware.py
150b35a34b146497ebbce5b72f65fa63  cusc_idv/migrations/0001_initial.py
ee397f6baebc770692d35e6161342024  cusc_idv/migrations/0002_phone_number.py
797b418ea9f0d5a9d759cc2254417a0e  cusc_idv/migrations/0003_phone_e164.py
fcfb5c97e88ca2a0c47be9ecc47b5020  cusc_idv/migrations/0004_v06_ten_anh_chuc_mung.py
d41d8cd98f00b204e9800998ecf8427e  cusc_idv/migrations/__init__.py
aa4b7496c9c7fe3761ce9b2e700c9022  cusc_idv/models.py
2a47af3304a3c4ab51e3097a9f0326cf  cusc_idv/permissions.py
fb26b917fa76ae8d923bea1ead236d60  cusc_idv/phone_countries.py
9531e4c753110407e1ca7a542f766b82  cusc_idv/qr.py
7d7a3da7d057ad8850c6afa5cab72124  cusc_idv/rules.py
504e81f5e21dff30e4011800a7e58ebe  cusc_idv/serializers.py
aa7095aad4374a66d804a84ccfeca96a  cusc_idv/services.py
26122d0843841555ffdb4675531a5dc3  cusc_idv/settings.py
006e387ab926474dfeeb3c34f44a0159  cusc_idv/signals.py
e6f290ec9caba2cee3b117708aab8b6b  cusc_idv/templates/cusc_idv/_site_footer.html
314fb00836c5b28386026e9d275c8e77  cusc_idv/templates/cusc_idv/_site_header.html
1f5e5e5f5ab5d4998cdec4bc1e522d47  cusc_idv/templates/cusc_idv/cert_request.html
00fac08836eda4bf3fa6b2b0d4dede21  cusc_idv/templates/cusc_idv/review_base.html
f362bca89dff613218c98e664260a9b1  cusc_idv/templates/cusc_idv/review_detail.html
0432c0a69635de4f937a2c6cddd6a17d  cusc_idv/templates/cusc_idv/review_list.html
d020fd8ce5b63db7e6d24177febfd542  cusc_idv/templates/cusc_idv/verify.html
d53d174a45f149232dceab4014ae3006  cusc_idv/ui.py
dcd296b8d1fd41c7a5dca82345d38a14  cusc_idv/urls.py
aaaec718d376f59862dcb70d4b98f5c0  cusc_idv/utils.py
029727a87af530bb444205b62f22cc6d  cusc_idv/views.py
99160c0837d148562462172aba3eb116  cusc_idv/views_cert.py
9a139b9b2d20465d3f844b43cf6e4a72  cusc_idv/views_review.py
1ccccd56302b0e1740c46817f2309425  setup.py
bea48b1ee4456bab05e8f310a52d795b  trien-khai/mfe/CuscIdvCard.js
48ec55674fd9ee12ce61bd2935df1254  trien-khai/mfe/patch_mfe_idv.py
CUSC_EOF
cd ~
```

```bash
find ~/cusc-idv -type f -not -path "*/vendor/*" -not -name "*.pyc" | wc -l
```

**Kết quả đúng:** lệnh 1: **cả 40 dòng** `: OK`. Dòng nào `FAILED` thì tạo lại đúng file đó. Lệnh 2 in `40`.

---

## Phần 4. Cài `cusc-idv` vào LMS

Thứ tự quan trọng: **cài gói vào LMS trước, bật cấu hình (Phần 5) sau**. Bật cấu hình trước thì LMS báo `No module named 'cusc_idv'`.

### Bước 4.1. Gắn thư mục code vào container LMS

**Mục đích:** `~/cusc-idv` trên máy ảo hiện ra trong container LMS ở `/mnt/cusc-idv`.

```bash
tutor mounts add "lms:$HOME/cusc-idv:/mnt/cusc-idv"
```

```bash
tutor mounts list | grep cusc-idv
```

**Kết quả đúng:** lệnh 2 có dòng chứa `/mnt/cusc-idv`. Chỉ thêm mount cho `lms`, không đụng mount của MFE.

### Bước 4.2. Lưu cấu hình và tạo lại container LMS

**Mục đích:** Áp dụng mount mới. Gói `cusc-certificate` nằm trong image nên không bị ảnh hưởng.

```bash
tutor config save && tutor dev start -d lms
```

**Kết quả đúng:** không báo lỗi; có `Started` hoặc `Running` cho `tutor_dev-lms-1`.

### Bước 4.3. LMS đã thấy thư mục code

**Mục đích:** Xác nhận mount đã vào container.

```bash
tutor dev exec lms ls /mnt/cusc-idv
```

**Kết quả đúng:** in ra `cusc_idv  setup.py  trien-khai`.

### Bước 4.4. Cài plugin vào Python của LMS

**Mục đích:** Đăng ký gói `cusc-idv` (chế độ `-e`: sửa code không phải cài lại).

```bash
tutor dev exec lms pip install -e /mnt/cusc-idv
```

```bash
tutor dev exec lms pip show cusc-idv
```

**Kết quả đúng:** lệnh 1 dòng cuối `Successfully installed cusc-idv-0.6.3`. Lệnh 2 có `Name: cusc-idv`, `Version: 0.6.3`, đường dẫn `/mnt/cusc-idv`.

### Bước 4.5. Cài thư viện đọc mã QR zxing-cpp

**Mục đích:** Cài vào `~/cusc-idv/vendor` (nằm trên máy ảo) nên **không mất** khi container LMS được tạo lại; không đụng numpy của Open edX.

```bash
tutor dev exec lms pip install --target /mnt/cusc-idv/vendor "zxing-cpp==3.1.1"
```

```bash
tutor dev exec lms python -c "import cusc_idv.qr as q; print('zxing-cpp OK' if q._zxing() else 'THIEU zxing-cpp')"
```

**Kết quả đúng:** lệnh 1: `Successfully installed zxing-cpp-3.1.1`. Lệnh 2: `zxing-cpp OK`.

### Bước 4.6. Tạo bảng dữ liệu

**Mục đích:** Chạy 3 migration của plugin.

```bash
tutor dev exec lms ./manage.py lms migrate cusc_idv
```

```bash
tutor dev exec lms ./manage.py lms showmigrations cusc_idv
```

**Kết quả đúng:** lệnh 1 có `Applying cusc_idv.0001_initial... OK`, `0002_phone_number... OK`, `0003_phone_e164... OK`, `0004_v06_ten_anh_chuc_mung... OK`. Lệnh 2: 4 dòng đều `[X]`.

### Bước 4.7. Khởi động lại LMS và kiểm tra đường dẫn

**Mục đích:** LMS nạp plugin và các đường dẫn mới.

```bash
tutor dev restart lms && sleep 40
```

```bash
curl -s --resolve local.openedx.io:8000:127.0.0.1 -o /dev/null -w "xac-thuc -> %{http_code}\n" http://local.openedx.io:8000/api/cusc-idv/xac-thuc/
curl -s --resolve local.openedx.io:8000:127.0.0.1 -o /dev/null -w "chung-chi -> %{http_code}\n" "http://local.openedx.io:8000/api/cusc-idv/chung-chi/?khoa=course-v1:test+test+test"
```

**Kết quả đúng:** cả 2 dòng `302` (chưa đăng nhập nên chuyển sang trang đăng nhập). `404` là plugin chưa nạp (Phần 11); `000` là LMS chưa lên xong, chờ thêm.

---

## Phần 5. Bật bắt buộc xác thực trước khi cấp chứng chỉ

Plugin Tutor `cusc_idv` (file `cusc_idv.yml`) bật yêu cầu xác minh, gắn bộ chặn vào filter **tạo** chứng chỉ (`certificate.creation.requested`) và 2 middleware. Plugin chứng chỉ dùng filter **hiển thị** (`certificate.render.started`) nên hai bên không đè nhau; file này còn viết theo kiểu **cộng thêm** vào cấu hình sẵn có cho chắc.

### Bước 5.1. Tạo file cấu hình `trien-khai/cusc_idv.yml`

**Mục đích:** lưu cấu hình Tutor trong thư mục code (file thứ 33).

```bash
cat > ~/cusc-idv/trien-khai/cusc_idv.yml << 'CUSC_EOF'
name: cusc_idv
version: 0.5.0

patches:
  openedx-lms-development-settings: |
    # ---- CUSC IDV: bat buoc xac minh danh tinh truoc khi cap chung chi ----
    FEATURES["ENABLE_CERTIFICATES_IDV_REQUIREMENT"] = True
    ENABLE_CERTIFICATES_IDV_REQUIREMENT = True
    # Cong them vao cau hinh filter san co (KHONG ghi de cau hinh cua plugin khac, vd cusc_certificate)
    OPEN_EDX_FILTERS_CONFIG = globals().get("OPEN_EDX_FILTERS_CONFIG") or {}
    _cusc_idv_f = OPEN_EDX_FILTERS_CONFIG.setdefault("org.openedx.learning.certificate.creation.requested.v1", {})
    _cusc_idv_f["fail_silently"] = False
    _cusc_idv_f["pipeline"] = list(_cusc_idv_f.get("pipeline") or [])
    if "cusc_idv.filters.RequireIdentityVerification" not in _cusc_idv_f["pipeline"]:
        _cusc_idv_f["pipeline"].append("cusc_idv.filters.RequireIdentityVerification")
    for _cusc_idv_m in ["cusc_idv.middleware.AdminVietnamTimezoneMiddleware",
                        "cusc_idv.middleware.BlockLegacyIdVerificationMiddleware"]:
        if _cusc_idv_m not in MIDDLEWARE:
            MIDDLEWARE.append(_cusc_idv_m)
    CUSC_IDV_MAX_SUBMISSIONS_PER_DAY = 3
    CUSC_IDV_REQUIRE_QR = True

  openedx-lms-production-settings: |
    # ---- CUSC IDV: bat buoc xac minh danh tinh truoc khi cap chung chi ----
    FEATURES["ENABLE_CERTIFICATES_IDV_REQUIREMENT"] = True
    ENABLE_CERTIFICATES_IDV_REQUIREMENT = True
    # Cong them vao cau hinh filter san co (KHONG ghi de cau hinh cua plugin khac, vd cusc_certificate)
    OPEN_EDX_FILTERS_CONFIG = globals().get("OPEN_EDX_FILTERS_CONFIG") or {}
    _cusc_idv_f = OPEN_EDX_FILTERS_CONFIG.setdefault("org.openedx.learning.certificate.creation.requested.v1", {})
    _cusc_idv_f["fail_silently"] = False
    _cusc_idv_f["pipeline"] = list(_cusc_idv_f.get("pipeline") or [])
    if "cusc_idv.filters.RequireIdentityVerification" not in _cusc_idv_f["pipeline"]:
        _cusc_idv_f["pipeline"].append("cusc_idv.filters.RequireIdentityVerification")
    for _cusc_idv_m in ["cusc_idv.middleware.AdminVietnamTimezoneMiddleware",
                        "cusc_idv.middleware.BlockLegacyIdVerificationMiddleware"]:
        if _cusc_idv_m not in MIDDLEWARE:
            MIDDLEWARE.append(_cusc_idv_m)
    CUSC_IDV_MAX_SUBMISSIONS_PER_DAY = 3
    CUSC_IDV_REQUIRE_QR = True
CUSC_EOF
```

**Kết quả đúng:** lệnh không in ra gì.

### Bước 5.2. Chép vào thư mục plugin, bật, lưu cấu hình

**Mục đích:** Tutor đọc plugin từ `$(tutor plugins printroot)`. `cp -n` không bao giờ ghi đè file có sẵn.

```bash
cp -n ~/cusc-idv/trien-khai/cusc_idv.yml "$(tutor plugins printroot)/cusc_idv.yml" && ls "$(tutor plugins printroot)"
```

```bash
tutor plugins enable cusc_idv && tutor config save && tutor dev restart lms && sleep 40
```

**Kết quả đúng:** lệnh 1 có `cusc_certificate.py`, `cusc_certificate_templates`, `cusc_idv.yml`. Lệnh 2 báo `Plugin cusc_idv enabled`, `Configuration saved`. Không cần build image.

### Bước 5.3. Kiểm tra cấu hình: xác thực đã bật, chứng chỉ vẫn nguyên

**Mục đích:** Cả 2 plugin cùng hoạt động.

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from django.conf import settings as s; c = s.OPEN_EDX_FILTERS_CONFIG; print('RENDER :', c.get('org.openedx.learning.certificate.render.started.v1')); print('CREATE :', c.get('org.openedx.learning.certificate.creation.requested.v1')); print('FLAGS  :', [s.FEATURES.get(k) for k in ('CERTIFICATES_HTML_VIEW', 'CERTIFICATES_INSTRUCTOR_GENERATION', 'CUSTOM_CERTIFICATE_TEMPLATES_ENABLED', 'ENABLE_CERTIFICATES_IDV_REQUIREMENT')]); print('MW     :', [m for m in s.MIDDLEWARE if 'cusc' in m])" 2>/dev/null
```

```bash
tutor plugins list | grep cusc
```

**Kết quả đúng:** 

- `RENDER :` có `cusc_cert.filters.AddCuscLayout`, `cusc_cert.filters.AddCertificateQrCode`.
- `CREATE :` có `'fail_silently': False` và `cusc_idv.filters.RequireIdentityVerification`.
- `FLAGS  : [True, True, True, True]`.
- `MW     :` có 2 dòng `cusc_idv.middleware...`.
- Lệnh 2: `cusc_certificate` và `cusc_idv` đều `enabled`.

---

## Phần 6. Tài khoản Giáo vụ

Người được duyệt hồ sơ: tài khoản Quản trị hệ thống (superuser, vd `admin`) và các tài khoản trong nhóm **Giáo vụ**.

### Bước 6.1. Tạo tài khoản Giáo vụ (TÀI KHOẢN TEST)

**Mục đích:** Lệnh hỏi mật khẩu, bạn tự đặt. Đã có tài khoản thì bỏ qua lệnh 1.

```bash
tutor dev do createuser giaovu1 giaovu1@example.com
```

```bash
tutor dev exec lms ./manage.py lms cusc_idv_giaovu add giaovu1 && tutor dev exec lms ./manage.py lms cusc_idv_giaovu list
```

**Kết quả đúng:** lệnh 2 in `Nhom 'Giáo vụ': giaovu1`. Trang duyệt: `http://local.openedx.io:8000/api/cusc-idv/duyet/`.

---

## Phần 7. Trang Tài khoản và Hồ sơ (MFE): chuyển trang xác minh cũ, khung Xác thực danh tính

Học viên vào `http://apps.local.openedx.io:1997/account/id-verification` (trang xác minh mặc định của Open edX) sẽ tự chuyển sang trang xác thực CCCD. **Chỉ sửa 1 route** trong `src/index.jsx` và thêm 1 file, không xóa gì, không đụng header/footer CUSC.

### Bước 7.1. Sao lưu file sẽ sửa và xem route hiện tại

**Mục đích:** Giữ bản gốc; biết dòng sẽ sửa.

```bash
cp -n ~/micro-frontend/frontend-app-account/src/index.jsx ~/micro-frontend/frontend-app-account/src/index.jsx.bak-cusc-idv
```

```bash
grep -n "id-verification\|IdVerification\|CuscIdvRedirect" ~/micro-frontend/frontend-app-account/src/index.jsx
```

**Kết quả đúng:** lệnh 2 có dòng `path="/id-verification/*"` và dòng `element={<...IdVerification... />}` (hoặc `CuscIdvRedirect` nếu đã sửa sẵn).

### Bước 7.2. Tạo trang chuyển hướng

**Mục đích:** Component chuyển `/id-verification` sang `/api/cusc-idv/xac-thuc/`.

```bash
mkdir -p ~/micro-frontend/frontend-app-account/src/cusc-idv
cat > ~/micro-frontend/frontend-app-account/src/cusc-idv/CuscIdvRedirect.jsx << 'CUSC_EOF'
import { useEffect } from 'react';
import { getConfig } from '@edx/frontend-platform';

// Trang xac thuc mac dinh cua Open edX -> chuyen sang trang xac thuc CCCD cua CUSC
const CuscIdvRedirect = () => {
  useEffect(() => {
    window.location.replace(`${getConfig().LMS_BASE_URL}/api/cusc-idv/xac-thuc/`);
  }, []);
  return null;
};

export default CuscIdvRedirect;
CUSC_EOF
```

**Kết quả đúng:** không in ra gì.

### Bước 7.3. Đổi route `/id-verification` sang trang chuyển hướng

**Mục đích:** Chỉ thay component của route `/id-verification/*`, phần còn lại giữ nguyên.

```bash
python3 - << 'CUSC_EOF'
import os, re
p = os.path.expanduser("~/micro-frontend/frontend-app-account/src/index.jsx")
s = open(p, encoding="utf-8").read()
if "<CuscIdvRedirect" in s:
    print("DA CO | index.jsx da dung CuscIdvRedirect, khong sua gi them")
    raise SystemExit
m = re.search(r'(path="/?id-verification(?:/\*)?"\s*element=\{)<([A-Za-z0-9_]+)\s*/>(\})', s)
if not m:
    print("LOI  | khong tim thay route id-verification trong index.jsx, gui ket qua buoc sao luu/xem route cho nguoi ho tro")
    raise SystemExit(1)
old = m.group(2)
s = s[:m.start()] + m.group(1) + "<CuscIdvRedirect />" + m.group(3) + s[m.end():]
# Component cu khong con dung -> bo dong import cua no (tranh loi eslint no-unused-vars)
t = re.sub(r'^import\s+%s\s+from\s+[\'"][^\'"]+[\'"];?[ \t]*\n' % old, '', s, count=1, flags=re.M)
if not re.search(r'\b%s\b' % old, t):
    s = t
s = "import CuscIdvRedirect from './cusc-idv/CuscIdvRedirect';\n" + s
open(p, "w", encoding="utf-8").write(s)
print("OK   | /id-verification -> CuscIdvRedirect (thay cho %s)" % old)
CUSC_EOF
```

```bash
grep -n "CuscIdvRedirect" ~/micro-frontend/frontend-app-account/src/index.jsx
```

**Kết quả đúng:** lệnh 1 in `OK   | /id-verification -> CuscIdvRedirect ...` (hoặc `DA CO ...`). Lệnh 2 có dòng `import CuscIdvRedirect ...` và dòng `element={<CuscIdvRedirect />}`. In `LOI` thì không có gì bị sửa.

### Bước 7.4. Áp dụng thay đổi MFE Account

**Mục đích:** MFE Account chạy chế độ dev từ thư mục mount, chỉ cần khởi động lại để biên dịch lại, **không build image**.

```bash
tutor dev restart account && sleep 60 && tutor dev logs --tail=20 account
```

**Kết quả đúng:** log có `compiled successfully` (hoặc `webpack ... compiled`). Đăng nhập học viên, mở `http://apps.local.openedx.io:1997/account/` (vẫn header/footer CUSC) và `http://apps.local.openedx.io:1997/account/id-verification` (tự chuyển sang `http://local.openedx.io:8000/api/cusc-idv/xac-thuc/`).

### Bước 7.5. Gắn khung "Xác thực danh tính" vào trang Hồ sơ / Tài khoản

**Mục đích:** Học viên thấy trạng thái xác thực ngay trên trang Hồ sơ (phía trên *Profile information*) hoặc Tài khoản, có nút **Xác thực ngay** để xác thực **trước khi học**; đã xác thực thì ghi *không cần xác thực lại*. Lệnh chỉ chép 1 file JS và thêm 1 dòng import vào `src/index.jsx` của MFE **đang mount** (sao lưu `index.jsx.bak-cusc-idv-card`).

```bash
tutor mounts list | grep -E "frontend-app-(profile|account)"
```

```bash
python3 ~/cusc-idv/trien-khai/mfe/patch_mfe_idv.py
```

**Kết quả đúng:** lệnh 1 có `frontend-app-account` (và `frontend-app-profile` nếu MFE Hồ sơ được mount). Lệnh 2: dòng `OK     | frontend-app-...` cho mỗi MFE đã mount (MFE chưa mount ghi `BO QUA`), dòng cuối `TIEP THEO: tutor dev restart profile account` (hoặc chỉ `account`).

### Bước 7.6. Biên dịch lại MFE vừa gắn khung

**Mục đích:** Chạy đúng lệnh `TIEP THEO` vừa in (không build image), ví dụ:

```bash
tutor dev restart profile account && sleep 90 && tutor dev logs --tail=15 profile account
```

**Kết quả đúng:** log có `compiled successfully`. Học viên mở `http://apps.local.openedx.io:1995/profile/u/<tên đăng nhập>` (hoặc `http://apps.local.openedx.io:1997/account/`) + **Ctrl+F5**: phía trên *Profile information* có khung **Xác thực danh tính** (chưa xác thực: 🪪 + nút **Xác thực ngay**). Hồ sơ của người khác thì không có khung. Chỉ có `account` thì bỏ chữ `profile` trong lệnh.

**Khôi phục nếu cần:**

```bash
cp ~/micro-frontend/frontend-app-account/src/index.jsx.bak-cusc-idv ~/micro-frontend/frontend-app-account/src/index.jsx && tutor dev restart account
```

Chỉ gỡ khung Xác thực danh tính (giữ chuyển trang):

```bash
for a in profile account; do f=~/micro-frontend/frontend-app-$a/src/index.jsx; [ -f $f.bak-cusc-idv-card ] && cp $f.bak-cusc-idv-card $f && echo "KHOI PHUC $a"; done; tutor dev restart profile account
```

**Snapshot:** `XacThucDanhTinh_OK`.

---

## Phần 8. Khóa học: nút Cấp chứng chỉ, chương Bắt đầu, khóa test

Nút là một link tới `http://local.openedx.io:8000/api/cusc-idv/chung-chi/?khoa=<mã khóa học>`, đặt trong **unit cuối khóa**, soạn bằng **Raw HTML** trong Studio. Không sửa MFE. Mỗi khóa cần chứng chỉ thêm unit này **một lần**.

| Tình trạng học viên | Khi bấm nút |
|---|---|
| Chưa ghi danh | Báo chưa ghi danh |
| Đã có chứng chỉ | "Chứng chỉ của bạn đã được cấp" + nút **Xem chứng chỉ** |
| Chưa đạt điểm | Báo chưa đạt, có nút Xem tiến độ |
| Đã đạt, **chưa xác thực CCCD** | Chuyển sang trang xác thực `/api/cusc-idv/xac-thuc/?khoa=...` |
| Đã đạt, hồ sơ đang chờ duyệt | Trang xác thực báo "Hồ sơ đang chờ duyệt" |
| Đã đạt, **đã xác thực** | Cấp chứng chỉ ngay, hiện nút **Xem chứng chỉ** |

### Bước 8.1. Lấy mã khóa học

**Mục đích:** Mã dạng `course-v1:TOCHUC+MAKHOA+DOT`, gắn vào nút.

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from openedx.core.djangoapps.content.course_overviews.models import CourseOverview as C; [print(c.id, '|', c.display_name) for c in C.objects.all()]" 2>/dev/null
```

**Kết quả đúng:** mỗi dòng `mã khóa học | tên khóa học`, vd `course-v1:OpenedX+DemoX+DemoCourse | Open edX Demo Course`.

### Bước 8.2. Thêm unit "Nhận chứng chỉ" (Studio, admin)

**Mục đích:** Đặt nút vào nội dung khóa học.

1. Mở đề cương:

```text
http://apps.local.openedx.io:2001/authoring/course/course-v1:OpenedX+DemoX+DemoCourse
```

2. Ở **section cuối**: **+ New subsection**, đặt tên `Nhận chứng chỉ`; trong đó **+ New unit**, đặt tên `Nhận chứng chỉ`.
3. Trong unit: **Add new component → Text → Raw HTML** (không chọn Text thường, vì Text thường hiện mã HTML thành chữ).
4. Xóa nội dung mẫu, dán đoạn dưới (khóa khác thì đổi mã khóa trong link), bấm **Save**:

```html
<div style="text-align:center;margin:28px 0">
  <p style="margin:0 0 14px;color:#374151">Hoàn thành khóa học? Bấm nút bên dưới để nhận chứng chỉ.
  Nếu chưa xác thực danh tính, hệ thống sẽ hướng dẫn bạn xác thực bằng CCCD.</p>
  <a href="http://local.openedx.io:8000/api/cusc-idv/chung-chi/?khoa=course-v1:OpenedX+DemoX+DemoCourse"
     target="_top"
     style="display:inline-block;padding:13px 30px;background:#9D0054;color:#fff;border-radius:10px;font-weight:600;font-size:16px;text-decoration:none">
    🎓 Cấp chứng chỉ
  </a>
</div>
```

5. Bấm **Publish** (**bắt buộc**, không Publish thì học viên không thấy).

- `target="_top"` **bắt buộc**: thiếu thì trang xác thực mở lọt trong khung bài học.
- Dấu `+` trong mã khóa để nguyên. Máy chủ thật có tên miền khác thì đổi `http://local.openedx.io:8000`.

**Kết quả đúng:** unit hiện nút hồng đậm "🎓 Cấp chứng chỉ", trạng thái **Published**.

### Bước 8.3. Kiểm tra khóa đã có nút (đã Publish)

**Mục đích:** Xác nhận học viên sẽ thấy nút.

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from opaque_keys.edx.keys import CourseKey; from xmodule.modulestore.django import modulestore; k = CourseKey.from_string('course-v1:OpenedX+DemoX+DemoCourse'); ms = modulestore(); [print('CO NUT | unit:', ms.get_item(b.parent).display_name, '|', b.location) for b in ms.get_items(k, qualifiers={'category': 'html'}) if 'cusc-idv/chung-chi' in (b.data or '')] or print('KHONG CO NUT (hoac chua Publish)')" 2>/dev/null
```

**Kết quả đúng:** `CO NUT | unit: Nhận chứng chỉ | ...`. Học viên thấy nút ở trang học (cổng 2000): menu trái → subsection **Nhận chứng chỉ** cuối khóa.

### Khóa test *Lập Trình Căn Bản* (tùy chọn, để test nhanh chứng chỉ)

Khóa `course-v1:CUSC+TEST02+2026` có 1 câu hỏi `1 + 1 = ?` chiếm 100% điểm (trả lời đúng là đạt), unit nút Cấp chứng chỉ, chứng chỉ đã kích hoạt (người ký `Lê Hoàng Thảo – Director`, `10 Training Hours`), tự học. Tạo hoàn toàn bằng lệnh, không cần Studio. Tài khoản admin tên khác thì đổi `username='admin'` trong các lệnh.

### Bước 8.4. Tạo tổ chức CUSC

**Mục đích:** Studio chỉ cho tạo khóa thuộc tổ chức có sẵn (ô Organization báo *No options* nếu chưa có).

```bash
tutor dev exec -T cms ./manage.py cms shell -c "from organizations.models import Organization as O; o, moi = O.objects.get_or_create(short_name='CUSC', defaults={'name': 'Cantho University Software Center', 'active': True}); print('TO CHUC CUSC:', 'TAO MOI' if moi else 'DA CO', '| active:', o.active)" 2>/dev/null
```

**Kết quả đúng:** `TO CHUC CUSC: TAO MOI | active: True` (hoặc `DA CO`).

### Bước 8.5. Tạo khóa

**Mục đích:** Tạo khóa rỗng, admin là người quản lý khóa, ngày bắt đầu 13/11/2026.

```bash
tutor dev exec -T cms ./manage.py cms shell -c "from django.core.management import call_command; from django.contrib.auth import get_user_model as G; u = G().objects.get(username='admin'); call_command('create_course', 'split', str(u.id), 'CUSC', 'TEST02', '2026', 'Lập Trình Căn Bản', '2026-11-13'); print('DA TAO KHOA course-v1:CUSC+TEST02+2026')" 2>/dev/null
```

**Kết quả đúng:** dòng cuối `DA TAO KHOA course-v1:CUSC+TEST02+2026`. Báo `DuplicateCourseError` là khóa đã có: làm tiếp bước sau.

### Bước 8.6. Tạo nội dung khóa test

**Mục đích:** Tự học, cách tính điểm, câu hỏi, unit nút Cấp chứng chỉ, chứng chỉ kích hoạt, Overrides; Publish và đưa vào Catalog. Chạy lại nhiều lần không bị trùng.

```bash
tutor dev exec -T cms ./manage.py cms shell <<'CUSC_EOF' 2>/dev/null
KHOA = 'course-v1:CUSC+TEST02+2026'
from datetime import datetime, timezone as tz
from django.contrib.auth import get_user_model
from django.core.management import call_command
from opaque_keys.edx.keys import CourseKey
from xmodule.modulestore import ModuleStoreEnum
from xmodule.modulestore.django import modulestore

u = get_user_model().objects.get(username='admin')
k = CourseKey.from_string(KHOA)
store = modulestore()

CAU_HOI = """<problem>
<multiplechoiceresponse>
<label>1 + 1 = ?</label>
<choicegroup type="MultipleChoice">
<choice correct="false">1</choice>
<choice correct="true">2</choice>
<choice correct="false">3</choice>
</choicegroup>
</multiplechoiceresponse>
</problem>"""

NUT = """<div style="text-align:center;margin:28px 0">
  <p style="margin:0 0 14px;color:#374151">Hoàn thành khóa học? Bấm nút bên dưới để nhận chứng chỉ.
  Nếu chưa xác thực danh tính, hệ thống sẽ hướng dẫn bạn xác thực bằng CCCD.</p>
  <a href="http://local.openedx.io:8000/api/cusc-idv/chung-chi/?khoa=""" + KHOA + """"
     target="_top"
     style="display:inline-block;padding:13px 30px;background:#9D0054;color:#fff;border-radius:10px;font-weight:600;font-size:16px;text-decoration:none">
    🎓 Cấp chứng chỉ
  </a>
</div>"""


def con(parent, kind, bid, **fields):
    """Tao khoi con (chay lai nhieu lan khong bi trung)."""
    loc = k.make_usage_key(kind, bid)
    if store.has_item(loc):
        print('DA CO    |', kind, bid)
        return store.get_item(loc)
    print('TAO MOI  |', kind, bid)
    return store.create_child(u.id, parent.location, kind, block_id=bid, fields=fields)


with store.branch_setting(ModuleStoreEnum.Branch.draft_preferred, k):
    course = store.get_course(k)
    course.self_paced = True                                   # tu hoc: dat la xem chung chi ngay
    course.start = datetime(2026, 11, 13, tzinfo=tz.utc)
    course.enrollment_start = datetime(2026, 11, 13, tzinfo=tz.utc)
    course.grading_policy = {                                  # 1 bai Homework = 100%, dat >= 50%
        'GRADER': [{'type': 'Homework', 'min_count': 1, 'drop_count': 0, 'short_label': 'HW', 'weight': 1.0}],
        'GRADE_CUTOFFS': {'Pass': 0.5},
    }
    course.cert_html_view_overrides = {'cusc_don_vi': 'Cantho University Software Center',
                                       'cusc_thoi_luong': '10 Training Hours'}
    course.certificates = {'certificates': [{                  # chung chi da kich hoat, 1 nguoi ky
        'id': 1, 'name': 'Chung chi CUSC', 'description': 'Chung chi khoa hoc', 'is_active': True,
        'version': 1, 'course_title': '',
        'signatories': [{'id': 1, 'name': 'Lê Hoàng Thảo', 'title': 'Director', 'organization': 'CUSC',
                         'signature_image_path': ''}],
    }]}
    store.update_item(course, u.id)
    course = store.get_course(k)

    ch = con(course, 'chapter', 'chuong_1', display_name='Chương 1')
    sq = con(ch, 'sequential', 'bai_kiem_tra', display_name='Bài kiểm tra', graded=True, format='Homework')
    vt = con(sq, 'vertical', 'cau_hoi_1', display_name='Câu hỏi 1')
    con(vt, 'problem', 'cau_hoi_1_pb', display_name='Câu hỏi 1', data=CAU_HOI, max_attempts=3)

    ch2 = con(course, 'chapter', 'hoan_thanh', display_name='Hoàn thành')
    sq2 = con(ch2, 'sequential', 'nhan_chung_chi', display_name='Nhận chứng chỉ')
    vt2 = con(sq2, 'vertical', 'nhan_chung_chi_unit', display_name='Nhận chứng chỉ')
    con(vt2, 'html', 'nut_cap_chung_chi', display_name='Nhận chứng chỉ', data=NUT, editor='raw')

    store.publish(course.location, u.id)
print('DA PUBLISH', KHOA)
call_command('reindex_course', KHOA)
print('DA DUA VAO TIM KIEM (Catalog)')
CUSC_EOF
```

**Kết quả đúng:** 8 dòng `TAO MOI  | ...` (chạy lại thì `DA CO`), rồi `DA PUBLISH course-v1:CUSC+TEST02+2026` và `DA DUA VAO TIM KIEM (Catalog)`.

### Bước 8.7. Chế độ honor cho khóa test

**Mục đích:** Có chế độ honor thì mới cấp chứng chỉ.

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from opaque_keys.edx.keys import CourseKey; from openedx.core.djangoapps.content.course_overviews.models import CourseOverview; from common.djangoapps.course_modes.models import CourseMode; k = CourseKey.from_string('course-v1:CUSC+TEST02+2026'); m, moi = CourseMode.objects.get_or_create(course=CourseOverview.get_from_id(k), mode_slug='honor', defaults={'mode_display_name': 'Honor', 'min_price': 0, 'currency': 'usd'}); print('honor:', 'TAO MOI' if moi else 'DA CO', '| che do:', [x.mode_slug for x in CourseMode.objects.filter(course_id=k)])" 2>/dev/null
```

**Kết quả đúng:** `honor: TAO MOI | che do: [...'honor'...]`.

### Bước 8.8. Kiểm tra khóa test

**Mục đích:** Khóa đủ điều kiện cấp chứng chỉ.

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from opaque_keys.edx.keys import CourseKey; from xmodule.modulestore.django import modulestore; from common.djangoapps.course_modes.models import CourseMode; from openedx.core.djangoapps.content.course_overviews.models import CourseOverview as O; k = CourseKey.from_string('course-v1:CUSC+TEST02+2026'); ms = modulestore(); c = ms.get_course(k); o = O.get_from_id(k); cf = (c.certificates or {}).get('certificates', []); print('TEN      :', o.display_name, '| tu hoc:', o.self_paced, '| bat dau:', o.start); print('CHE DO   :', [m.mode_slug for m in CourseMode.objects.filter(course_id=k)]); print('CHUNG CHI:', [x.get('is_active') for x in cf], '| nguoi ky:', [s.get('title') for x in cf for s in x.get('signatories', [])]); print('DIEM DAT :', c.grade_cutoffs, '| loai bai:', [(g['type'], g['weight']) for g in c.raw_grader]); print('NUT      :', any('cusc-idv/chung-chi' in (b.data or '') for b in ms.get_items(k, qualifiers={'category': 'html'}))); print('OVERRIDES:', c.cert_html_view_overrides)" 2>/dev/null
```

**Kết quả đúng:** 

```text
TEN      : Lập Trình Căn Bản | tu hoc: True | bat dau: 2026-11-13 00:00:00+00:00
CHE DO   : [... 'honor' ...]
CHUNG CHI: [True] | nguoi ky: ['Director']
DIEM DAT : {'Pass': 0.5} | loai bai: [('Homework', 1.0)]
NUT      : True
OVERRIDES: {'cusc_don_vi': 'Cantho University Software Center', 'cusc_thoi_luong': '10 Training Hours'}
```

Học viên mở `http://apps.local.openedx.io:1998/catalog/` (hoặc thẳng `http://local.openedx.io:8000/courses/course-v1:CUSC+TEST02+2026/about`) → **Enroll** → **Chương 1 → Bài kiểm tra** chọn **2** → **Submit** (đạt 100%) → **Hoàn thành → Nhận chứng chỉ** → **🎓 Cấp chứng chỉ**.

### Chương *Bắt đầu: Xác thực danh tính* (xác thực trước khi học)

Chương đầu tiên của khóa, học viên vào khóa là gặp. Khung tự đọc tình trạng: chưa xác thực có nút **Xác thực ngay** (học trước, xác thực sau cũng được); đang chờ duyệt; bị từ chối (nút **Gửi lại hồ sơ**); đã xác thực (✅, *không cần xác thực lại*). Xác thực **không bắt buộc** để vào học, chỉ bắt buộc khi xin chứng chỉ. **Mỗi khóa mới phải chạy lại lệnh** (thêm mã khóa vào `DS_KHOA`).

### Bước 8.9. Thêm chương Bắt đầu vào khóa học

**Mục đích:** Tạo chương *Bắt đầu → Xác thực danh tính* và đưa lên vị trí đầu tiên. Chạy lại nhiều lần không bị trùng; khóa không có thì bỏ qua.

```bash
tutor dev exec -T cms ./manage.py cms shell <<'CUSC_EOF' 2>/dev/null
# Them chuong "Bat dau: Xac thuc danh tinh" len DAU khoa hoc (chay lai nhieu lan khong bi trung)
DS_KHOA = ['course-v1:CUSC+TEST02+2026', 'course-v1:OpenedX+DemoX+DemoCourse']
from django.contrib.auth import get_user_model
from opaque_keys.edx.keys import CourseKey
from xmodule.modulestore import ModuleStoreEnum
from xmodule.modulestore.django import modulestore

u = get_user_model().objects.get(username='admin')
store = modulestore()

KHUNG = """<div id="cusc-idv-start" style="border:1px solid #e5e7eb;border-radius:12px;padding:24px 20px;text-align:center;max-width:680px;margin:10px auto">
  <div id="cusc-idv-ic" style="font-size:42px;line-height:1">🪪</div>
  <h3 style="margin:10px 0 8px;color:#0b3d91">Xác thực danh tính (CCCD)</h3>
  <p id="cusc-idv-msg" style="color:#4b5563;margin:0 0 6px">Đang kiểm tra tình trạng xác thực của bạn…</p>
  <p id="cusc-idv-sub" style="color:#6b7280;font-size:14px;margin:0 0 14px"></p>
  <a id="cusc-idv-btn" href="http://local.openedx.io:8000/api/cusc-idv/xac-thuc/" target="_top"
     style="display:none;padding:12px 26px;background:#9D0054;color:#fff;border-radius:10px;font-weight:600;text-decoration:none">Xác thực ngay</a>
</div>
<script>
(function () {
  var ic = document.getElementById('cusc-idv-ic'), msg = document.getElementById('cusc-idv-msg');
  var sub = document.getElementById('cusc-idv-sub'), btn = document.getElementById('cusc-idv-btn');
  function show(icon, text, note, button) {
    ic.textContent = icon; msg.textContent = text; sub.textContent = note || '';
    if (button) { btn.textContent = button; btn.style.display = 'inline-block'; } else { btn.style.display = 'none'; }
  }
  fetch('/api/cusc-idv/v1/status/', { credentials: 'same-origin', headers: { Accept: 'application/json' } })
    .then(function (r) { if (!r.ok) { throw new Error(r.status); } return r.json(); })
    .then(function (d) {
      var s = d.submission, ma = s && s.ma_ho_so ? ' (mã hồ sơ ' + s.ma_ho_so + ')' : '';
      if (d.verified) {
        show('✅', 'Bạn đã xác thực danh tính' + ma + '.',
             'Không cần xác thực lại. Học xong, bấm Cấp chứng chỉ ở cuối khóa là nhận chứng chỉ ngay.', '');
      } else if (s && s.status === 'pending') {
        show('⏳', 'Hồ sơ xác thực' + ma + ' đang chờ duyệt.',
             'Bạn cứ học bình thường. Khi được duyệt, chứng chỉ sẽ được cấp ngay lúc bạn hoàn thành khóa học.', 'Xem hồ sơ');
      } else if (s && s.status === 'rejected') {
        show('❌', 'Hồ sơ xác thực' + ma + ' chưa được chấp nhận: ' + (s.reject_reason || 'thông tin chưa hợp lệ') + '.',
             'Vui lòng gửi lại hồ sơ để được cấp chứng chỉ khi hoàn thành khóa học.', 'Gửi lại hồ sơ');
      } else {
        show('🪪', 'Để nhận chứng chỉ khi hoàn thành khóa học, bạn cần xác thực danh tính bằng CCCD.',
             'Bạn có thể xác thực ngay bây giờ, trước khi học (khoảng 3 phút, chỉ 1 lần cho mọi khóa học). Cũng có thể học trước, xác thực sau.',
             'Xác thực ngay');
      }
    })
    .catch(function () {
      show('🪪', 'Bạn có thể xác thực danh tính bằng CCCD ngay bây giờ, trước khi học.',
           'Chỉ cần làm 1 lần cho mọi khóa học.', 'Xác thực ngay');
    });
})();
</script>"""

for KHOA in DS_KHOA:
    k = CourseKey.from_string(KHOA)
    if store.get_course(k) is None:
        print('BO QUA   |', KHOA, '| khong co khoa nay')
        continue
    with store.branch_setting(ModuleStoreEnum.Branch.draft_preferred, k):
        if store.has_item(k.make_usage_key('chapter', 'bat_dau')):
            print('DA CO    |', KHOA)
            continue
        course = store.get_course(k)
        ch = store.create_child(u.id, course.location, 'chapter', block_id='bat_dau',
                                fields={'display_name': 'Bắt đầu'})
        sq = store.create_child(u.id, ch.location, 'sequential', block_id='xac_thuc_truoc',
                                fields={'display_name': 'Xác thực danh tính'})
        vt = store.create_child(u.id, sq.location, 'vertical', block_id='xac_thuc_truoc_unit',
                                fields={'display_name': 'Xác thực danh tính'})
        store.create_child(u.id, vt.location, 'html', block_id='xac_thuc_truoc_html',
                           fields={'display_name': 'Xác thực danh tính', 'data': KHUNG, 'editor': 'raw'})
        # dua chuong moi len dau khoa hoc
        course = store.get_course(k)
        children = list(course.children)
        i = [c.block_id for c in children].index('bat_dau')
        children.insert(0, children.pop(i))
        course.children = children
        store.update_item(course, u.id)
        store.publish(ch.location, u.id)
        print('TAO MOI  |', KHOA, '| chuong "Bat dau" o vi tri dau tien')
CUSC_EOF
```

**Kết quả đúng:** mỗi khóa 1 dòng `TAO MOI  | course-v1:... | chuong "Bat dau" o vi tri dau tien` (chạy lại thì `DA CO`, khóa chưa có thì `BO QUA`). Học viên vào khóa (**Ctrl+F5**): menu trái có chương đầu **Bắt đầu → Xác thực danh tính**; bấm **Xác thực ngay** mở trang xác thực ở cả cửa sổ.

---

## Phần 9. Trang chủ chuyển sang Catalog (cổng 1998)

Trang chủ `http://local.openedx.io:8000/` chỉ chuyển sang Catalog MFE (`http://apps.local.openedx.io:1998/catalog/`) khi `ENABLE_CATALOG_MICROFRONTEND` bật. Plugin `mfe` bật `True`, nhưng plugin **`homepage`** ghi đè lại thành **`False`** (nằm sau trong settings). Cách sửa: ghi `True` vào **Site configuration** của site mà LMS đang dùng: giá trị này được ưu tiên hơn settings, **không cần sửa/tắt plugin `homepage`**, không mất khi build lại (nằm trong database).

### Bước 9.1. Xem nguyên nhân (chỉ đọc)

**Mục đích:** Thấy dòng `False` của plugin `homepage`.

```bash
grep -n "ENABLE_CATALOG_MICROFRONTEND\|CATALOG_MICROFRONTEND_URL" "$(tutor config printroot)/env/apps/openedx/settings/lms/development.py"
```

**Kết quả đúng:** có dòng `ENABLE_CATALOG_MICROFRONTEND = True` (plugin `mfe`), `CATALOG_MICROFRONTEND_URL = "http://apps.local.openedx.io:1998/catalog"` và **sau đó** dòng `ENABLE_CATALOG_MICROFRONTEND = False` (plugin `homepage`).

### Bước 9.2. Bật Catalog trong Site configuration của site LMS

**Mục đích:** Tìm đúng site LMS dùng cho địa chỉ `local.openedx.io:8000` (không phải `example.com`), ghi `ENABLE_CATALOG_MICROFRONTEND = True`, giữ nguyên các khóa khác có sẵn, rồi thử bằng test client.

```bash
tutor dev exec -T lms ./manage.py lms shell <<'CUSC_EOF' 2>/dev/null
from django.conf import settings
from django.core.cache import cache
from django.test import Client, RequestFactory
from django.contrib.sites.shortcuts import get_current_site
from openedx.core.djangoapps.site_configuration.models import SiteConfiguration as SC
site = get_current_site(RequestFactory().get('/', HTTP_HOST=settings.LMS_BASE))
cfg, moi = SC.objects.get_or_create(site=site, defaults={'enabled': True, 'site_values': {}})
v = dict(cfg.site_values or {})
v['ENABLE_CATALOG_MICROFRONTEND'] = True
cfg.site_values = v
cfg.enabled = True
cfg.save()
cache.clear()
print('SITECFG  :', site.id, site.domain, '| tao moi' if moi else '| cap nhat', '|', dict(v))
print('CATALOG  :', settings.CATALOG_MICROFRONTEND_URL)
resp = Client(HTTP_HOST=settings.LMS_BASE).get('/')
print('CLIENT / :', resp.status_code, resp.get('Location'))
CUSC_EOF
```

**Kết quả đúng:** `SITECFG  : <số> local.openedx.io:8000 | ... | {... 'ENABLE_CATALOG_MICROFRONTEND': True}`, `CATALOG  : http://apps.local.openedx.io:1998/catalog`, `CLIENT / : 301 http://apps.local.openedx.io:1998/catalog/`. `CATALOG` ra `None` là Tutor chưa bật Catalog MFE: dừng lại.

### Bước 9.3. Khởi động lại LMS, xóa cache, kiểm tra

**Mục đích:** LMS đang chạy còn nhớ cấu hình cũ của site, phải khởi động lại; trang chủ cũ còn trong cache. `restart` **không** làm mất `cusc-idv`.

```bash
tutor dev restart lms && sleep 60
```

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from django.core.cache import cache; cache.clear(); print('DA XOA CACHE')" 2>/dev/null
```

```bash
curl -s --resolve local.openedx.io:8000:127.0.0.1 -o /dev/null -w "TRANG CHU -> %{http_code} %{redirect_url}\n" http://local.openedx.io:8000/
curl -s --resolve local.openedx.io:8000:127.0.0.1 -o /dev/null -w "cusc-idv -> %{http_code}\n" http://local.openedx.io:8000/api/cusc-idv/xac-thuc/
```

**Kết quả đúng:** `DA XOA CACHE`; `TRANG CHU -> 301 http://apps.local.openedx.io:1998/catalog/`; `cusc-idv -> 302`. Ra `200` thì chạy lại lệnh xóa cache rồi curl (lần curl trước đã lưu trang cũ vào cache). Trên Windows mở `http://local.openedx.io:8000/` + **Ctrl+F5** → tự chuyển sang Catalog, cả khi đã đăng nhập.

---

## Phần 10. Cho phép camera trên trình duyệt

Trang chạy `http://` (chưa HTTPS) nên trình duyệt chặn camera. Làm trên **máy tính của người test** (Windows), không phải máy ảo. Máy chủ thật có HTTPS thì không cần.

### Bước 10.1. Bật quyền camera cho địa chỉ http

**Mục đích:** Cho trang xác thực dùng camera chụp chân dung.

1. Mở `chrome://flags` (Edge: `edge://flags`), tìm `insecure`.
2. Mục **Insecure origins treated as secure**, nhập:

```text
http://local.openedx.io:8000,http://apps.local.openedx.io:1997
```

3. Chọn **Enabled**, bấm **Relaunch**.

**Kết quả đúng:** ở trang xác thực bấm **Bật camera** thì trình duyệt hỏi quyền; cho phép thì thấy hình.

---

## Phần 11. Khi container LMS bị tạo lại (sau mỗi lần build)

`pip install -e /mnt/cusc-idv` (Bước 4.4) ghi vào **bên trong container LMS** nên mất khi container bị tạo lại. Mọi thứ khác vẫn còn.

| Mất khi tạo lại container | Vẫn còn |
|---|---|
| Đăng ký gói `cusc-idv` | Code `~/cusc-idv`, thư viện `~/cusc-idv/vendor`, dữ liệu MySQL (hồ sơ, phôi, template, Site configuration), ảnh CCCD, plugin `cusc_idv.yml`, nhóm Giáo vụ, gói `cusc-certificate` (nằm trong image) |

**Thao tác làm tạo lại container LMS:** `tutor images build openedx-dev` (kể cả build lại khi sửa plugin chứng chỉ), `tutor mounts add/remove` rồi `tutor dev start`, `tutor dev launch`, `tutor dev dc down` rồi `start`, nâng cấp Tutor. **`tutor dev restart lms` thì không mất.**

**Dấu hiệu:** `/api/cusc-idv/...` báo `404`; `pip show cusc-idv` báo `not found`; log có `No module named 'cusc_idv'`.

### Bước 11.1. Kiểm tra và cài lại

**Mục đích:** Đăng ký lại plugin, không phải làm lại bước nào khác.

```bash
tutor dev exec lms pip show cusc-idv || tutor dev exec lms pip install -e /mnt/cusc-idv
```

```bash
tutor dev restart lms && sleep 40 && curl -s --resolve local.openedx.io:8000:127.0.0.1 -o /dev/null -w "xac-thuc -> %{http_code}\n" http://local.openedx.io:8000/api/cusc-idv/xac-thuc/
```

**Kết quả đúng:** lệnh 1 in `Name: cusc-idv` (còn) hoặc `Successfully installed cusc-idv-0.6.3` (vừa cài lại). Lệnh 2 in `302`.

### Bước 11.2. Trường hợp LMS không khởi động được (`service "lms" is not running`)

**Mục đích:** cấu hình gọi `cusc_idv` mà gói chưa cài: tạm tắt plugin cấu hình, cài gói, bật lại. Không ảnh hưởng `cusc_certificate`.

```bash
tutor plugins disable cusc_idv && tutor config save && tutor dev start -d lms && sleep 40
tutor dev exec lms pip install -e /mnt/cusc-idv
tutor plugins enable cusc_idv && tutor config save && tutor dev restart lms
```

**Kết quả đúng:** `Successfully installed cusc-idv-0.6.3`; sau 40 giây `tutor dev exec lms pip show cusc-idv` có `Name: cusc-idv`.

---

## Phần 12. Kiểm thử: test nhanh và test toàn bộ luồng

Dùng **tài khoản mới**, chưa có chứng chỉ, chưa xác thực. Học viên ở **cửa sổ ẩn danh**, admin/Giáo vụ ở cửa sổ thường. Ảnh CCCD test **chưa gắn với tài khoản nào khác** (1 CCCD – 1 tài khoản) và **không dùng CCCD thật của người khác**.

### Bước 12.1. Tạo học viên test (TÀI KHOẢN TEST)

**Mục đích:** Lệnh hỏi mật khẩu, bạn tự đặt.

```bash
tutor dev do createuser hocvien03 hocvien03@example.com
```

**Kết quả đúng:** không báo lỗi.

### Bước 12.2. Test nhanh: cho tài khoản đạt khóa mà không cần học

**Mục đích:** Ghi thẳng điểm 100% (đạt), tự ghi danh `honor` nếu chưa ghi danh hoặc đang `audit`. Test nhiều tài khoản thì thêm tên vào `DS_TAI_KHOAN`. **Chỉ dùng cho tài khoản test.**

```bash
tutor dev exec -T lms ./manage.py lms shell <<'CUSC_EOF' 2>/dev/null
DS_TAI_KHOAN = ['hocvien03']
KHOA = 'course-v1:OpenedX+DemoX+DemoCourse'
from django.contrib.auth import get_user_model
from opaque_keys.edx.keys import CourseKey
from common.djangoapps.student.models import CourseEnrollment
from lms.djangoapps.grades.models import PersistentCourseGrade
from lms.djangoapps.grades.api import CourseGradeFactory
k = CourseKey.from_string(KHOA)
for ten in DS_TAI_KHOAN:
    u = get_user_model().objects.get(username=ten)
    e = CourseEnrollment.get_enrollment(u, k)
    if not e or not e.is_active or e.mode == 'audit':
        CourseEnrollment.enroll(u, k, mode='honor')
    PersistentCourseGrade.update_or_create(u.id, k, percent_grade=1.0, letter_grade='Pass', passed=True, grading_policy_hash='cusc-test-nhanh')
    g = CourseGradeFactory().read(u, course_key=k)
    e = CourseEnrollment.get_enrollment(u, k)
    print('TEST NHANH', ten, '| ghi danh:', e.mode, '| diem:', round(g.percent * 100), '% | dat:', g.passed)
CUSC_EOF
```

**Kết quả đúng:** `TEST NHANH hocvien03 | ghi danh: honor | diem: 100 % | dat: True`. Sau lệnh này **đừng làm bài** trong khóa bằng tài khoản đó (hệ thống sẽ tính lại điểm thật).

### Bước 12.3. Lệnh xem trạng thái học viên (chạy sau mỗi bước test)

**Mục đích:** Biết học viên đang ở đâu trong luồng. Đổi `hocvien03` thành tài khoản cần xem.

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from django.contrib.auth import get_user_model as G; from opaque_keys.edx.keys import CourseKey; from common.djangoapps.student.models import CourseEnrollment as E; from lms.djangoapps.grades.api import CourseGradeFactory as F; from lms.djangoapps.verify_student.services import IDVerificationService as V; from lms.djangoapps.certificates.models import GeneratedCertificate as C; from cusc_idv.models import IdentitySubmission as S; u = G().objects.get(username='hocvien03'); k = CourseKey.from_string('course-v1:OpenedX+DemoX+DemoCourse'); e = E.get_enrollment(u, k); g = F().read(u, course_key=k); c = C.certificate_for_student(u, k); s = S.objects.filter(user=u).order_by('-pk').first(); print('GHI DANH:', e.mode if e else None, '| DIEM:', round((g.percent or 0)*100), '% | DAT:', g.passed, '| HO SO CCCD:', s.status if s else None, '| XAC THUC:', V.user_is_verified(u), '| CHUNG CHI:', c.status if c else None, c.verify_uuid if c else '')" 2>/dev/null
```

**Kết quả đúng:** 

| Lúc | Phải thấy |
|---|---|
| Sau test nhanh | `DAT: True`, `HO SO CCCD: None`, `XAC THUC: False`, `CHUNG CHI: None` |
| Sau khi học viên gửi CCCD | `HO SO CCCD:` trạng thái chờ duyệt, `CHUNG CHI: None` |
| Sau khi Giáo vụ bấm Duyệt | `XAC THUC: True`, `CHUNG CHI: downloadable <mã 32 ký tự>` |

### Bước 12.4. Kiểm tra bộ chặn: chưa xác thực thì không cấp được

**Mục đích:** Thử cấp chứng chỉ trực tiếp (như Instructor Dashboard hay hệ thống tự cấp khi đạt) cho tài khoản **đã đạt nhưng chưa xác thực**. Chạy sau test nhanh, **trước** khi gửi CCCD.

```bash
tutor dev exec -T lms ./manage.py lms shell <<'CUSC_EOF' 2>/dev/null
from django.contrib.auth import get_user_model
from opaque_keys.edx.keys import CourseKey
from lms.djangoapps.certificates.generation_handler import generate_certificate_task
u = get_user_model().objects.get(username='hocvien03')
try:
    print('KET QUA :', generate_certificate_task(u, CourseKey.from_string('course-v1:OpenedX+DemoX+DemoCourse'), delay_seconds=0))
except Exception as e:
    print('BI CHAN :', type(e).__name__, '-', e)
CUSC_EOF
```

**Kết quả đúng:** `BI CHAN : CertificateGenerationNotAllowed - Học viên chưa xác minh danh tính (CCCD).` Ra `KET QUA : False` là tài khoản chưa đạt/chưa ghi danh honor (chạy lại test nhanh). Lệnh trạng thái vẫn `CHUNG CHI: None`.

### Bước 12.5. Test toàn bộ luồng

Link nút (dùng thay cho bấm nút trong unit khi test): `http://local.openedx.io:8000/api/cusc-idv/chung-chi/?khoa=course-v1:OpenedX+DemoX+DemoCourse`

| # | Ai | Thao tác | Kết quả đúng |
|---|---|---|---|
| 1 | hocvien03 | Đăng nhập (ẩn danh), vào khóa, mở unit **Nhận chứng chỉ**, bấm **🎓 Cấp chứng chỉ** khi **chưa đạt** (trước test nhanh) | Trang báo chưa đạt, có nút Xem tiến độ |
| 2 | admin | Chạy lệnh test nhanh (Bước 12.2) | `dat: True` |
| 3 | hocvien03 | Bấm lại nút | **Tự chuyển** sang `/api/cusc-idv/xac-thuc/?khoa=...`, khung "Xác thực danh tính để nhận chứng chỉ". Lệnh trạng thái: `CHUNG CHI: None` |
| 4 | hocvien03 | Mục 1: tải ảnh mặt trước CCCD (có QR) và mặt sau | "✓ Đã đọc thông tin từ mã QR"; mục 2 tự hiện họ tên, số CCCD, ngày sinh |
| 5 | hocvien03 | Mục 3: số điện thoại `0912345678`; thử đổi quốc gia sang Nhật, nhập `090 1234 5678` | Viền xanh, "Số điện thoại hợp lệ: +84912345678" / "+819012345678"; danh sách quốc gia có cờ |
| 6 | hocvien03 | Mục 4: Bật camera, Chụp ảnh | Đếm 3-2-1, hiện ảnh chân dung |
| 7 | hocvien03 | Mục 5: tích đồng ý, **Gửi hồ sơ xác thực** | "⏳ Hồ sơ đang chờ duyệt" |
| 8 | giaovu1 / admin | Mở `http://local.openedx.io:8000/api/cusc-idv/duyet/` | Hồ sơ hocvien03 ở trạng thái Chờ duyệt; tìm được bằng `0912` hoặc số CCCD |
| 9 | giaovu1 / admin | Mở hồ sơ, xem 3 ảnh và thông tin, bấm **✅ Duyệt hồ sơ** | Đã duyệt; số điện thoại dạng `+84 912345678`. Lệnh trạng thái: `XAC THUC: True`, `CHUNG CHI: downloadable` |
| 10 | hocvien03 | Bấm lại nút (hoặc tải lại trang xác thực → **Nhận chứng chỉ**) | Màn hình **"🎉 Chúc mừng <họ tên>!"** + **pháo giấy** (chỉ lần đầu), nút **Xem chứng chỉ**, **Sao chép link chia sẻ**. Email chúc mừng được gửi 1 lần (Phần 12 cuối) |
| 11 | hocvien03 | Bấm **Xem chứng chỉ**, **Ctrl+F5** | Phôi CUSC 2026: **họ tên đúng theo CCCD** (chữ có chân, xanh), `OPEN EDX DEMO COURSE`, `Cantho University Software Center`, `40 Training Hours`, ngày cấp dạng `November 12, 2026`, `CUSC-2026-000xxx`, `DIRECTOR` · `Lê Hoàng Thảo`, **mã QR + link** |
| 12 | hocvien03 | Quét QR bằng điện thoại; bấm **In / Lưu PDF** → Lưu dưới dạng PDF, tick **Đồ họa nền** | QR mở đúng link chứng chỉ; PDF A4 ngang đúng 1 trang |
| 13 | admin | Mở link chứng chỉ thêm `?chinh=1` | Khung ghi chứng chỉ giữ **phôi cusc-2026, phiên bản 1** (lúc cấp) |
| 13b | hocvien03 | Mở trang Hồ sơ của mình (Bước 7.5) | Khung ✅ **Đã xác thực** + "Không cần xác thực lại…" |
| 13c | hocvien03 | Ghi danh khóa thứ 2, đạt, bấm Cấp chứng chỉ | Nhận chứng chỉ ngay, **không** xác thực lại |
| 13e | hocvien03 | Ở trang chứng chỉ (mở từ **Xem chứng chỉ** hoặc quét QR) bấm **Ctrl+F5** | Đúng ảnh `MauKetQua_TrangXacMinh.png`: dải xanh **Chứng chỉ hợp lệ** ("…trên hệ thống CUSC Academy") → chứng chỉ → 4 nút **Tải PNG**, **Tải PDF**, **Facebook**, **Sao chép** → khung **Thông tin xác minh** (học viên, khóa học, đơn vị cấp, thời lượng, ngày cấp, mã xác thực, link) |
| 13f | hocvien03 | Bấm **Tải PNG** / **Tải PDF** / **Sao chép** | Tải về `CUSC-2026-000xxx.png` (chỉ phần chứng chỉ, nền trắng) / `CUSC-2026-000xxx.pdf` (1 trang A4 ngang) / dòng *"Đã sao chép link xác thực."*. Tải PNG/PDF cần máy người xem có Internet |
| 13g | hocvien03 | **Ctrl+P**; mở Preview trong Studio | Bản in chỉ có chứng chỉ (không dải xanh, nút, khung thông tin); Preview không có các phần đó, còn nút **In / Lưu PDF** |
| 13h | hocvien03 | Trang Hồ sơ → **Xem chi tiết** | Mục **🗂 Hồ sơ của bạn**: mã hồ sơ, thông tin, 3 ô ảnh 🔒; **👁 Hiện ảnh** hiện 3 ảnh, **🙈 Ẩn ảnh** ẩn lại |
| 13i | admin | Trang duyệt, ô tìm kiếm gõ `HS-0000xx` rồi `u0000nn` | Ra đúng hồ sơ hocvien03 (tìm trong mọi trạng thái); email trong chi tiết hồ sơ nằm trên 1 dòng |
| 13d | admin | Mở hồ sơ hocvien03 ở trang duyệt | Có **Mã hồ sơ `HS-0000xx`**, ID tài khoản, *Thư mục ảnh trên server* `cusc_idv_private/u0000nn_hocvien03/` |

### Bước 12.6. Test các trường hợp bị chặn

| # | Thao tác | Kết quả đúng |
|---|---|---|
| 14 | Tài khoản thường (không phải Giáo vụ/QTHT) mở `/api/cusc-idv/duyet/` | Không có quyền (403) |
| 15 | Tài khoản khác gửi hồ sơ trùng số CCCD đã duyệt | Bị từ chối: số CCCD đã dùng cho tài khoản khác |
| 16 | CCCD có ngày sinh dưới 16 tuổi | Bị từ chối vì chưa đủ tuổi |
| 17 | Gửi quá 3 hồ sơ trong 1 ngày | Bị từ chối, báo vượt số lần nộp |
| 18 | Số điện thoại `0112345678` | Viền đỏ, không gửi được |
| 19 | Mở `http://local.openedx.io:8000/verify_student/start-flow/` (luồng cũ) | Tự chuyển sang trang xác thực CUSC |
| 20 | Giáo vụ bấm **Từ chối** kèm lý do | Học viên thấy "❌ Hồ sơ chưa được chấp nhận" + lý do, gửi lại được |
| 21 | Cấp thẳng cho tài khoản đã đạt nhưng chưa xác thực (Bước 12.4) | `BI CHAN : CertificateGenerationNotAllowed`, không có chứng chỉ |
| 22 | Tài khoản **đã có chứng chỉ từ trước** bấm nút | Hiện ngay "đã được cấp" (đúng thiết kế, không hỏi xác thực) |
| 23 | Mở hồ sơ của **người khác** trên trang Hồ sơ | **Không** có khung Xác thực danh tính |
| 24 | Tài khoản khác dán link ảnh `.../api/cusc-idv/v1/image/<số>/id_front/` của hocvien03 | *"Bạn không có quyền xem ảnh CCCD."* (403) |

### Bước 12.7. Kiểm tra dữ liệu sau khi test

**Mục đích:** Hồ sơ, xác minh, chứng chỉ và phôi đã ghi đúng.

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from django.contrib.auth import get_user_model as G; from cusc_idv.models import IdentitySubmission as S; from lms.djangoapps.verify_student.models import ManualVerification as M; from lms.djangoapps.certificates.models import GeneratedCertificate as GC; from cusc_cert.models import PhoiChungChi as P; u = G().objects.get(username='hocvien03'); [print('HO SO    :', s.id, s.full_name, s.phone_number, s.status) for s in S.objects.filter(user=u)]; [print('XAC MINH :', m.status, m.name) for m in M.objects.filter(user=u)]; [print('CHUNG CHI:', c.course_id, c.status, c.name, '| phoi:', getattr(P.objects.filter(verify_uuid=c.verify_uuid).first(), 'phien_ban', None), '| http://local.openedx.io:8000/certificates/' + c.verify_uuid) for c in GC.objects.filter(user=u)]" 2>/dev/null
```

**Kết quả đúng:** `HO SO    : ... +84912345678 approved`; `XAC MINH : approved <họ tên>`; `CHUNG CHI: ... downloadable <họ tên> | phoi: cusc-2026 – phiên bản 1 | http://...`. Họ tên ở cả 3 dòng là họ tên trên CCCD.

### Bước 12.8. Kiểm tra email chúc mừng và ảnh đã lưu

**Mục đích:** Email chúc mừng gửi 1 lần khi chứng chỉ được cấp; ảnh lưu đúng thư mục theo mã số học viên, đã thu nhỏ.

```bash
tutor dev logs --tail=300 lms 2>/dev/null | grep -i "chuc mung"
```

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from cusc_idv.models import CertificateCongrats as C; [print(c.user.username, '|', c.course_id, '| email:', c.emailed_at, '| da xem:', c.seen_at) for c in C.objects.select_related('user').order_by('-id')[:10]]" 2>/dev/null
```

```bash
ls -lh ~/.local/share/tutor/data/lms/cusc_idv_private/*hocvien03*/ && df -h ~/.local/share/tutor/data/lms
```

**Kết quả đúng:** log có `CUSC IDV: da gui email chuc mung chung chi ... cho hocvien03` (log `KHONG gui duoc email` = chưa có máy chủ email thật, xem Phần 13); lệnh 2 `hocvien03 | course-v1:... | email: <ngày giờ> | da xem: <ngày giờ>`; lệnh 3: thư mục `u0000nn_hocvien03` có 3 file trùng mã hồ sơ `HS-0000xx_mat-truoc.jpg`, `_mat-sau.jpg`, `_chan-dung.jpg` mỗi file dưới ~1 MB, và dòng ổ đĩa đang chứa ảnh (cột `Filesystem`, `Avail`). Thêm `sudo` nếu `Permission denied`.

**Email tới hộp thư thật (tùy chọn):** Tutor gửi qua dịch vụ `smtp` nội bộ, từ máy cá nhân thường bị chặn hoặc vào Spam. Muốn email tới thật, dùng máy chủ email thật, ví dụ Gmail với *Mật khẩu ứng dụng* (**không ghi mật khẩu thật vào tài liệu**):

```bash
tutor config save --set RUN_SMTP=false --set SMTP_HOST=smtp.gmail.com --set SMTP_PORT=587 --set SMTP_USE_TLS=true \
  --set SMTP_USERNAME=<email_gui@gmail.com> --set SMTP_PASSWORD='<MAT_KHAU_UNG_DUNG>' --set CONTACT_EMAIL=<email_gui@gmail.com>
tutor dev restart lms
```

Không cấu hình email thì màn hình chúc mừng vẫn hoạt động. Tắt email: thêm `CUSC_IDV_CONGRATS_EMAIL = False` vào 2 patch của `cusc_idv.yml`, `tutor config save && tutor dev restart lms`.

**Snapshot:** `ChungChi_IDV_HoanChinh`.

---

## Phần 13. Lỗi thường gặp và cách sửa

| Lỗi / dấu hiệu | Nguyên nhân | Cách sửa |
|---|---|---|
| Build lỗi `ImportError: cannot import name ... from 'cusc_cert'` (vd `signals`) | Thiếu file khi dán Phần 1 (thường thiếu khung admin.py) | Chạy Bước 1.16, dán lại file `FAILED`/thiếu, rồi build lại (Bước 1.19) |
| Build lỗi ở `pip install` (`exit code: 2`), `Temporary failure in name resolution`, `i/o timeout` | Máy ảo mất mạng/DNS | `ping -c 2 1.1.1.1`. Mất mạng: VirtualBox › Devices › Network › bỏ tick rồi tick lại **Connect Network Adapter**; `sudo resolvectl dns enp0s3 1.1.1.1 8.8.8.8`; build lại |
| VirtualBox tạm dừng máy, `VERR_DISK_FULL` | Ổ Windows đầy | Giải phóng chỗ trên Windows → Machine → bỏ **Pause** → chạy lại build |
| `pip show cusc-certificate` không có | Chưa build hoặc build lỗi | Bước 1.19 |
| Studio hiện **Under Construction / Coming Soon** | Đang đăng nhập tài khoản học viên | Sign out → đăng nhập admin (cửa sổ thường) |
| Studio có **2 khối Certificate details** | Cấu hình chứng chỉ bị tạo trùng | Xóa khối thứ 2 (Bước 2.2), giữ Activate |
| Chứng chỉ báo **Cannot Find Certificate** | Chưa bấm **Activate** trong Studio | Bước 2.2 |
| Studio báo khóa **không sử dụng chế độ cung cấp chứng chỉ** | Khóa chỉ có `audit` | Bước 2.1 |
| Chứng chỉ có chữ nhưng **nền trắng** | Chưa có mẫu phôi mặc định / ảnh phôi chưa tải | Bước 2.4; kiểm tra Bước 2.7 |
| TRAINING ORGANIZATION / DURATION in **tiếng Việt** | Advanced settings còn giá trị cũ | Bước 2.3 (xóa hết, dán JSON tiếng Anh) |
| Trang chứng chỉ lỗi **500** | Template dán thiếu | Mở lại bằng Notepad, Ctrl+A → Ctrl+C, dán đè vào template (honor và verified) |
| Chứng chỉ dùng template cũ | Template cũ còn ✓ Is active | Bước 2.5 (d): bỏ tick Is active template cũ |
| `?chinh=1` ghi *Chưa có phôi trong plugin…* | Chưa có mẫu phôi hoặc chưa tick Phôi mặc định | Bước 2.4 |
| Bấm **Lưu vị trí** báo 403 | Không phải staff / hết phiên | Đăng nhập lại admin |
| `/api/cusc-idv/...` báo **404**; `No module named 'cusc_idv'` | Container LMS bị tạo lại (vd sau build), mất đăng ký gói | Phần 11 |
| Bước 3.38 có dòng **FAILED** | Copy thiếu/thừa dòng | Tạo lại đúng file đó |
| Quét QR CCCD báo không đọc được, kiểm tra zxing in `THIEU zxing-cpp` | Chưa cài zxing-cpp | Bước 4.5, rồi `tutor dev restart lms` |
| Quét QR không đọc được dù `zxing-cpp OK` | Ảnh mờ, lóa, QR bị che/nhỏ | Chụp lại mặt trước, rõ mã QR |
| `migrate` báo **Conflicting migrations** | Có file migration lạ | Chỉ giữ 0001, 0002_phone_number, 0003_phone_e164; chuyển file lạ ra ngoài rồi migrate lại |
| Bước 5.3 thiếu `RENDER` hoặc `CREATE` | Plugin chưa bật / chưa config save / chưa restart | Phần 1 (RENDER) hoặc Phần 5 (CREATE) |
| Bấm nút → thấy ngay **"đã được cấp"**, không hỏi xác thực | Tài khoản đã có chứng chỉ từ trước | Đúng thiết kế. Test bằng tài khoản mới (Phần 12) |
| Bấm nút → **"chưa đạt"** dù đã test nhanh | Đã làm bài sau khi test nhanh nên điểm bị tính lại | Chạy lại Bước 12.2 |
| Lệnh trạng thái `GHI DANH: audit` | Ghi danh vào audit (không có chứng chỉ) | Bước 12.2 tự chuyển sang honor |
| Duyệt hồ sơ báo **trùng CCCD** | CCCD đã gắn với tài khoản khác | Dùng CCCD test khác |
| Đã duyệt, đã đạt nhưng trang báo **đang xử lý** | Khóa chưa Activate chứng chỉ, hoặc điểm mới nhất chưa đạt | Bước 2.7; lệnh trạng thái Bước 12.3; bấm **Kiểm tra lại** |
| Trang xác thực mở **lọt trong khung** bài học | Thiếu `target="_top"` | Sửa Raw HTML (Phần 8) |
| Unit hiện **mã HTML thành chữ** | Dùng Text thường | Thêm lại bằng **Text → Raw HTML** |
| Học viên **không thấy nút** | Chưa có unit hoặc chưa Publish | Phần 8, lệnh kiểm tra cuối Phần 8 |
| Trang chủ vẫn trang cũ, curl ra **200** | Plugin `homepage` đặt `False`; Site configuration ghi nhầm site; LMS chưa restart; cache | Bước 9.2 (tự tìm đúng site) → restart → xóa cache → curl lại |
| Trình duyệt **chặn camera** | Trang chạy http | Phần 10 |
| Studio tạo khóa: ô Organization báo **No options**, bấm Create đứng yên | Chưa có tổ chức / Studio chưa đọc được tổ chức | Tạo tổ chức và tạo khóa bằng lệnh (Phần 8, khóa test) |
| Khóa mới **không hiện trên Catalog** | Chưa đưa vào bộ tìm kiếm / ngày bắt đầu còn ở tương lai (mặc định 2030) | `tutor dev exec cms ./manage.py cms reindex_course <mã khóa>`; Schedule & details đặt ngày bắt đầu hôm qua. Ghi danh thẳng: `http://local.openedx.io:8000/courses/<mã khóa>/about` |
| Trang chứng chỉ **không có** dải xanh, 4 nút, khung Thông tin xác minh | Template bản cũ / đang mở Preview | Dán template bản mới (tìm được `xm-nut`) vào honor và verified (Bước 2.5); kiểm tra Bước 2.7 |
| **Tải PNG/PDF** báo *Không tạo được tệp…* | Máy người xem không có Internet (thư viện tạo ảnh tải lúc bấm) | Dùng **Ctrl+P → Lưu dưới dạng PDF** |
| Facebook không hiện ảnh xem trước | Đang chạy `local.openedx.io` (Facebook không đọc được) | Bình thường; chạy tên miền thật mới có |
| Dải xanh ghi sai tên hệ thống | Chưa đặt `PLATFORM_NAME` | Bước 2.6 (đặt tên CUSC Academy) |
| Học viên không thấy chương **Bắt đầu** | Chưa chạy lệnh cho khóa đó | Bước 8.9, thêm mã khóa vào `DS_KHOA` |
| Trang Hồ sơ **không có khung** Xác thực danh tính | MFE Hồ sơ chưa mount / chưa biên dịch lại / đang xem hồ sơ người khác | Bước 7.5; F12 → Console tìm `CUSC IDV` |
| Log MFE báo `Module not found ... cusc-idv/CuscIdvCard` | Chưa chép file JS | Chạy lại Bước 7.5 |
| Không nhận được **email chúc mừng** | Máy ảo chưa có máy chủ email thật (email bị chặn/vào Spam) | Xem log `CUSC IDV: da gui email chuc mung`; cấu hình SMTP thật (`tutor config save --set SMTP_HOST=...`). Màn hình chúc mừng vẫn hoạt động |
| Đầu trang các trang xác thực **không có logo** | Link logo sai/không tải được | Khai `CUSC_IDV_LOGO_URL = "<link ảnh>"` trong `cusc_idv.yml`, config save, restart lms |
| Camera báo **đã từ chối quyền** | Lỡ bấm Chặn | Ổ khóa trên thanh địa chỉ → Camera → Cho phép → tải lại |
| Danh sách quốc gia hiện `VN`, `JP` thay vì cờ | Máy học viên không có Internet (cờ tải từ CDN) | Bình thường, vẫn gửi được |
| Giáo vụ mở `/duyet/` bị **403** | Chưa vào nhóm Giáo vụ | Phần 6 |
| `/account/id-verification` không chuyển | MFE Account chưa biên dịch lại | Bước 7.4; Bước 7.3 phải in OK/DA CO |
| Log MFE Account lỗi biên dịch sau Phần 7 | `index.jsx` khác cấu trúc | Khôi phục bằng lệnh cuối Phần 7 |
| Nhiều tài khoản trên cùng trình duyệt bị lẫn | Cùng cookie đăng nhập | Admin cửa sổ thường, học viên cửa sổ ẩn danh |
| `curl` ra **000** hoặc **502** | LMS chưa chạy xong | Chờ thêm 30–60 giây |

---

## Phần 14. Sao lưu, chỉnh vị trí ô, đổi phôi

### Sao lưu khi chuyển sang máy khác

- Bộ `BoCaiDat_ChungChi_CUSC` (ảnh phôi, template HTML) và **file hướng dẫn này** (đủ code để tạo lại).
- `~/cusc_certificate_v21.tar.gz` (Phần 1), thư mục `~/cusc-idv` (gồm `vendor`).
- Database (mẫu phôi, phiên bản, template, asset, chứng chỉ, hồ sơ CCCD, Site configuration) và ảnh CCCD `~/.local/share/tutor/data/lms/cusc_idv_private` đi theo **snapshot/file nén máy ảo** hoặc bản sao lưu database.

### Trang quản lý phôi (Django Admin, admin)

| Trang | Link |
|---|---|
| Mẫu phôi | `http://local.openedx.io:8000/admin/cusc_cert/mauphoi/` |
| Phiên bản phôi (lịch sử) | `http://local.openedx.io:8000/admin/cusc_cert/phienbanphoi/` |
| Phôi theo template | `http://local.openedx.io:8000/admin/cusc_cert/phoitheotemplate/` |
| Phôi của chứng chỉ đã cấp | `http://local.openedx.io:8000/admin/cusc_cert/phoichungchi/` |
| Certificate templates | `http://local.openedx.io:8000/admin/certificates/certificatetemplate/` |

Không build lại, không sửa code. Mỗi lần **Lưu** hoặc **tải ảnh mới** tạo **phiên bản mới**; chứng chỉ đã cấp **giữ phôi lúc cấp**.

**Chỉnh vị trí các ô (kéo-thả):**

1. Admin mở `http://local.openedx.io:8000/certificates/course/course-v1:OpenedX+DemoX+DemoCourse?preview=honor&chinh=1` (hoặc link chứng chỉ thật thêm `?chinh=1`).
2. Bấm ô cần chỉnh → **kéo**. Ô ảnh kéo góc dưới phải để đổi cỡ. Phím mũi tên dời 0,1%, giữ Shift dời 1%.
3. **Lưu vị trí** → *"Đã lưu: phôi cusc-2026, phiên bản N…"* → **Ctrl+F5**.
4. Lỡ lưu sai: **Phiên bản phôi** → tick phiên bản muốn quay về → Action **"Dùng lại phiên bản này"** → **Go**.

**Đổi ảnh phôi (giữ vị trí ô):** Mẫu phôi → `cusc-2026` → **Tải ảnh phôi mới** → SAVE. Ảnh: JPG/PNG, A4 ngang, nên 3508×2480, phôi **trống**.

**Thêm phôi cho một khóa riêng:** Mẫu phôi → ADD (mã, tên, ảnh) → SAVE; rồi **Phôi theo template** → ADD → chọn template + mẫu phôi → SAVE (hoặc tick **Phôi mặc định** để dùng cho cả hệ thống). Mở Preview `&chinh=1` kéo ô vào chỗ trống → Lưu vị trí.

---

## Phụ lục. Đường dẫn, thư mục, dữ liệu

| Đường dẫn | Ai dùng | Nội dung |
|---|---|---|
| `http://apps.local.openedx.io:1998/catalog/` | Mọi người | Trang chủ (Catalog). `http://local.openedx.io:8000/` tự chuyển về đây |
| `http://local.openedx.io:8000/api/cusc-idv/xac-thuc/` | Học viên | Trang xác thực danh tính |
| `http://local.openedx.io:8000/api/cusc-idv/chung-chi/?khoa=<mã khóa>` | Học viên (qua nút) | Cấp chứng chỉ |
| `http://local.openedx.io:8000/api/cusc-idv/duyet/` | Admin, Giáo vụ | Danh sách hồ sơ, Duyệt / Từ chối |
| `http://local.openedx.io:8000/certificates/<verify_uuid>` | Mọi người | Chứng chỉ (thêm `?chinh=1` khi admin chỉnh vị trí) |
| `http://apps.local.openedx.io:1997/account/id-verification` | Học viên | Trang cũ, tự chuyển sang trang xác thực |
| `http://apps.local.openedx.io:2001/authoring/course/<mã khóa>/certificates` | Admin | Người ký, kích hoạt chứng chỉ |
| `http://apps.local.openedx.io:2001/authoring/course/<mã khóa>/settings/advanced` | Admin | Đơn vị, thời lượng (Overrides) |
| `http://local.openedx.io:8000/admin/cusc_cert/mauphoi/` | Admin | Mẫu phôi |

| Nơi | Nội dung |
|---|---|
| `$(tutor plugins printroot)/cusc_certificate.py` + `cusc_certificate_templates/` | Plugin Tutor + mã nguồn `cusc-certificate` (được COPY vào image khi build) |
| `$(tutor plugins printroot)/cusc_idv.yml` | Plugin Tutor bật xác thực (bản gốc ở `~/cusc-idv/trien-khai/`) |
| `~/cusc-idv` (máy ảo) = `/mnt/cusc-idv` (container LMS) | Mã nguồn `cusc-idv`; `vendor/` chứa zxing-cpp |
| `~/.local/share/tutor/data/lms/cusc_idv_private/u000092_<tên đăng nhập>/HS-000016_mat-truoc.jpg` (tên file = mã hồ sơ; trong container: `/openedx/data/cusc_idv_private`). Upload tối đa 5 MB/ảnh, lưu thu nhỏ 2000px (≈0,2–0,8 MB/ảnh) | Ảnh CCCD mặt trước, mặt sau, chân dung (riêng tư, không có link web) |
| `~/.local/share/tutor/data/openedx-media/certificate_template_assets/<số>/` | Ảnh phôi chứng chỉ |
| Bảng `cusc_cert_*` | Mẫu phôi, phiên bản, phôi theo template, phôi của chứng chỉ |
| Bảng `cusc_idv_identitysubmission` | Hồ sơ CCCD; khi duyệt ghi thêm `verify_student_manualverification`, `auth_userprofile.name` |
| Site configuration của site `local.openedx.io:8000` | `ENABLE_CATALOG_MICROFRONTEND: true` (trang chủ Catalog) |

### Thông số `cusc-idv` có thể chỉnh

Thêm vào 2 patch của `cusc_idv.yml` (`$(tutor plugins printroot)/cusc_idv.yml`), rồi `tutor config save && tutor dev restart lms`.

| Thông số | Mặc định | Ý nghĩa |
|---|---|---|
| `CUSC_IDV_VALID_DAYS` | `36500` | Số ngày xác thực có hiệu lực (100 năm ≈ dùng mãi; Open edX mặc định 365) |
| `CUSC_IDV_MAX_UPLOAD_MB` | `5` | Dung lượng tối đa 1 ảnh khi upload |
| `CUSC_IDV_STORE_MAX_SIDE` | `2000` | Cạnh dài nhất của ảnh khi lưu (px); `0` = giữ nguyên cỡ |
| `CUSC_IDV_MAX_SUBMISSIONS_PER_DAY` | `3` | Số lần gửi hồ sơ tối đa trong 1 ngày |
| `CUSC_IDV_REQUIRE_QR` | `True` | Bắt buộc đọc được QR trên CCCD |
| `CUSC_IDV_CONGRATS_EMAIL` | `True` | Gửi email chúc mừng khi nhận chứng chỉ |
| `CUSC_IDV_ORG_NAME` | `Trung tâm Công nghệ Phần mềm Đại học Cần Thơ (CUSC)` | Tên đơn vị ký cuối email |
| `CUSC_IDV_LOGO_URL` | logo các MFE (`MFE_CONFIG["LOGO_URL"]`) | Logo ở đầu trang các trang xác thực |
| `CUSC_IDV_PRIVATE_ROOT` | `/openedx/data/cusc_idv_private` | Thư mục lưu ảnh trong container (= `~/.local/share/tutor/data/lms/cusc_idv_private`) |

**Mã số:** mã hồ sơ `HS-000016` = số thứ tự hồ sơ (tự tăng, tên file ảnh trùng mã này); mã tài khoản `u000092` = ID tài khoản (tên thư mục ảnh). Không lấy từ số CCCD. Tìm được bằng cả hai mã ở trang duyệt.

