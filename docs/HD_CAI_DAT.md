# Hướng dẫn cài đặt: Chứng thực danh tính + Chứng chỉ CUSC (bản dùng repo)

Bản này cài bằng `git clone` + `scripts/cai_dat.sh`. Muốn tự dán từng file code thay vì clone, xem bản làm tay đầy đủ [HD_CAI_DAT_THU_CONG_DAY_DU.md](HD_CAI_DAT_THU_CONG_DAY_DU.md).

## Quy ước

- Mỗi khung code là **một lần copy**, dán vào terminal máy ảo (user `ubuntu`).
- Tài liệu **không ghi mật khẩu thật**. Lệnh `createuser` sẽ hỏi mật khẩu, bạn tự đặt (gõ không hiện chữ là bình thường).
- `giaovu1`, `hocvien03` là **tài khoản test**.
- Admin dùng cửa sổ thường, học viên dùng **cửa sổ ẩn danh** (Ctrl+Shift+N).
- **Không có bước nào xóa file/thư mục** (`rm -rf`). File bị ghi đè được sao lưu trước.

---

## 1. Yêu cầu trước khi cài

| Cần có | Kiểm tra |
|---|---|
| Tutor 22.x, `tutor dev` chạy được | `tutor --version` và `tutor dev status` |
| Plugin `mfe` bật (Catalog, Hồ sơ, Tài khoản) | `tutor plugins list` |
| Khóa Demo `course-v1:OpenedX+DemoX+DemoCourse` (không bắt buộc) | không có thì các bước cho DemoX tự bỏ qua |
| Mạng Internet (build image, tải `zxing-cpp`) | `ping -c 2 1.1.1.1` |
| Ổ đĩa trống ≥ 10 GB | `df -h ~` |
| (Tùy chọn) Giao diện CUSC MFE trong `~/micro-frontend` đã `tutor mounts add` | `tutor mounts list` |

**Máy đang chạy bản cài tay cũ** (có `~/cusc-idv`, mount `/mnt/cusc-idv`): không cần chạy lại script. Nếu vẫn muốn chuyển sang repo, chụp snapshot rồi chạy `cai_dat.sh --bo-qua-build`; gói `cusc-idv` sẽ được đăng ký lại từ `/mnt/cusc-openedx/cusc-idv` (dữ liệu và ảnh giữ nguyên).

---

## 2. Cài đặt

### Bước 2.1. Tải repo

Repo Public thì clone không cần đăng nhập. Nếu repo chuyển sang Private, `git clone` hỏi **Username** (tài khoản GitHub) và **Password** = *Personal access token* (GitHub → Settings → Developer settings → Personal access tokens). Không dán token vào file nào trong repo.

```bash
git clone https://github.com/ptntran05-netizen/cusc-openedx.git ~/cusc-openedx && ls ~/cusc-openedx
```

**Kết quả đúng:** thấy `README.md  cusc-certificate  cusc-idv  docs  phoi  scripts  tutor-plugins`.

### Bước 2.2. Chạy cài tự động

**Mục đích:** Cài cả 2 plugin, phôi, template, cấu hình khóa, trang chủ Catalog, khung Xác thực trong MFE. Mất 15–40 phút (lâu nhất là build image). Nếu chưa có tài khoản `admin`, script dừng lại hỏi mật khẩu để tạo.

```bash
bash ~/cusc-openedx/scripts/cai_dat.sh --khoa-test 2>&1 | tee ~/cusc_cai_dat.log
```

Script làm lần lượt:

| Bước | Việc |
|---|---|
| 1 | Kiểm tra máy, tìm thư mục plugin Tutor |
| 2 | Chép plugin chứng chỉ vào thư mục plugin Tutor, bật `cusc_certificate`; gắn repo vào LMS tại `/mnt/cusc-openedx` |
| 3 | Build image `openedx-dev`, khởi động; tạo tài khoản `admin` nếu chưa có |
| 4 | `pip install -e` gói `cusc-idv`, cài `zxing-cpp` 3.1.1 vào `cusc-idv/vendor`, migrate `cusc_cert` và `cusc_idv` |
| 5 | Bật plugin `cusc_idv` (bắt buộc xác thực trước khi cấp chứng chỉ), đặt `PLATFORM_NAME = CUSC Academy` |
| 6 | Mẫu phôi `cusc-2026` (ảnh, vị trí ô, phiên bản 1) + template chứng chỉ **honor** và **verified** (bản có trang xác minh); tắt các template cũ đang bật |
| 7 | Khóa DemoX: chế độ honor, chứng chỉ kích hoạt (người ký Director · Lê Hoàng Thảo), đơn vị đào tạo, thời lượng |
| 8 | (`--khoa-test`) tổ chức CUSC + khóa *Lập Trình Căn Bản* (1 câu hỏi, đạt ≥ 50%) |
| 9 | Nút **🎓 Cấp chứng chỉ** ở cuối khóa DemoX (khóa test đã có sẵn) |
| 10 | Chương **Bắt đầu: Xác thực danh tính** ở đầu khóa (xác thực trước khi học) |
| 11 | Trang chủ `local.openedx.io:8000` chuyển sang Catalog `apps.local.openedx.io:1998/catalog/` |
| 12 | MFE Tài khoản: `/account/id-verification` chuyển sang trang xác thực CUSC; MFE Hồ sơ/Tài khoản: khung **Xác thực danh tính** (chỉ khi MFE được mount từ `~/micro-frontend`) |
| 13 | Kiểm tra tổng thể |

**Kết quả đúng:** cuối log có khung `XONG.`; phần kiểm tra tổng thể in phiên bản `0.6.3`, đủ 4 migration, `/api/cusc-idv/xac-thuc/ -> 302` (chuyển đăng nhập) và `/ -> 302 ...:1998/catalog/`. Có dòng `[LOI]` thì xem mục 6.

### Bước 2.3. Tài khoản Giáo vụ (TÀI KHOẢN TEST)

**Mục đích:** Người duyệt hồ sơ CCCD. Đã có tài khoản thì bỏ qua lệnh 1.

```bash
tutor dev do createuser giaovu1 giaovu1@example.com
```

```bash
tutor dev exec lms ./manage.py lms cusc_idv_giaovu add giaovu1 && tutor dev exec lms ./manage.py lms cusc_idv_giaovu list
```

**Kết quả đúng:** `Nhom 'Giáo vụ': giaovu1`. Trang duyệt: `http://local.openedx.io:8000/api/cusc-idv/duyet/`.

### Bước 2.4. Cho phép camera trên trình duyệt (máy của người test)

Trang chạy `http://` nên trình duyệt chặn camera. Máy chủ có HTTPS thì bỏ qua.

1. Mở `chrome://flags` (Edge: `edge://flags`), tìm `insecure`.
2. Mục **Insecure origins treated as secure**, nhập:

```text
http://local.openedx.io:8000,http://apps.local.openedx.io:1997
```

3. Chọn **Enabled**, bấm **Relaunch**.

### Bước 2.5. Khóa học khác

Thêm cấu hình chứng chỉ, nút Cấp chứng chỉ và chương Bắt đầu cho khóa khác (đổi mã khóa):

```bash
K="course-v1:TOCHUC+MA+DOT"
for f in cau_hinh_khoa them_nut_cap_chung_chi them_chuong_bat_dau; do
  { echo "DS_KHOA_CHON = ['$K']"; cat ~/cusc-openedx/scripts/$f.py; } | tutor dev exec -T cms ./manage.py cms shell
done
```

**Snapshot gợi ý:** `CUSC_IDV_ChungChi_OK`.

---

## 3. Kiểm thử

Dùng **tài khoản mới** (chưa có chứng chỉ, chưa xác thực). Ảnh CCCD test **không dùng CCCD thật của người khác**.

### Bước 3.1. Tạo học viên test và cho đạt khóa không cần học

```bash
tutor dev do createuser hocvien03 hocvien03@example.com
```

```bash
{ echo "DS_TAI_KHOAN_CHON = ['hocvien03']"; cat ~/cusc-openedx/scripts/test_nhanh.py; } | tutor dev exec -T lms ./manage.py lms shell 2>/dev/null
```

**Kết quả đúng:** `TEST NHANH hocvien03 | ... | ghi danh: honor | diem: 100 % | dat: True`. Sau đó **đừng làm bài** bằng tài khoản này (điểm sẽ bị tính lại). Khóa test: thêm dòng `echo "KHOA_CHON = 'course-v1:CUSC+TEST02+2026'";` vào trong `{ ... }`.

### Bước 3.2. Xem trạng thái học viên (chạy sau mỗi bước test)

```bash
{ echo "TAI_KHOAN_CHON = 'hocvien03'"; cat ~/cusc-openedx/scripts/trang_thai.py; } | tutor dev exec -T lms ./manage.py lms shell 2>/dev/null
```

| Lúc | Phải thấy |
|---|---|
| Sau test nhanh | `DAT: True`, `HO SO CCCD: None`, `XAC THUC: False`, `CHUNG CHI: None` |
| Sau khi học viên gửi CCCD | `HO SO CCCD: HS-0000xx pending`, `CHUNG CHI: None` |
| Sau khi Giáo vụ duyệt | `XAC THUC: True`, `CHUNG CHI: downloadable http://...` |

### Bước 3.3. Test toàn bộ luồng

Link nút: `http://local.openedx.io:8000/api/cusc-idv/chung-chi/?khoa=course-v1:OpenedX+DemoX+DemoCourse`

| # | Ai | Thao tác | Kết quả đúng |
|---|---|---|---|
| 1 | hocvien03 | Vào khóa, unit **Nhận chứng chỉ**, bấm **🎓 Cấp chứng chỉ** | **Tự chuyển** sang trang xác thực `/api/cusc-idv/xac-thuc/?khoa=...` |
| 2 | hocvien03 | Tải ảnh mặt trước CCCD (có QR) và mặt sau | "✓ Đã đọc thông tin từ mã QR"; tự điền họ tên, số CCCD, ngày sinh |
| 3 | hocvien03 | Số điện thoại `0912345678` | "Số điện thoại hợp lệ: +84912345678" |
| 4 | hocvien03 | Bật camera, Chụp ảnh, tích đồng ý, **Gửi hồ sơ xác thực** | "⏳ Hồ sơ đang chờ duyệt", có mã hồ sơ `HS-0000xx` |
| 5 | giaovu1 | Mở trang duyệt, tìm `HS-0000xx` (hoặc `0912`), mở hồ sơ, **✅ Duyệt hồ sơ** | Đã duyệt; email nằm trên 1 dòng; có thư mục ảnh `cusc_idv_private/u0000nn_hocvien03/` |
| 6 | hocvien03 | Bấm lại nút | **🎉 Chúc mừng <họ tên>!** + pháo giấy (lần đầu), nút **Xem chứng chỉ** |
| 7 | hocvien03 | **Xem chứng chỉ**, Ctrl+F5 | Giống `phoi/MauKetQua_TrangXacMinh.png`: dải xanh *Chứng chỉ hợp lệ … CUSC Academy*, phôi CUSC 2026 có họ tên theo CCCD, mã QR, 4 nút Tải PNG/Tải PDF/Facebook/Sao chép, khung Thông tin xác minh |
| 8 | hocvien03 | Trang Hồ sơ của mình | Khung ✅ **Đã xác thực** (dưới phần Profile information); **Xem chi tiết** → mục Hồ sơ của bạn, ảnh khóa 🔒, **👁 Hiện ảnh** |
| 9 | hocvien03 | Ghi danh khóa thứ 2, đạt, bấm Cấp chứng chỉ | Nhận ngay, **không** xác thực lại |

### Bước 3.4. Các trường hợp bị chặn

| # | Thao tác | Kết quả đúng |
|---|---|---|
| 10 | Tài khoản thường mở `/api/cusc-idv/duyet/` | 403 |
| 11 | Tài khoản khác gửi trùng số CCCD đã duyệt | Bị từ chối |
| 12 | Gửi quá 3 hồ sơ trong 1 ngày | Bị từ chối |
| 13 | Mở `http://local.openedx.io:8000/verify_student/start-flow/` | Chuyển sang trang xác thực CUSC |
| 14 | Giáo vụ **Từ chối** kèm lý do | Học viên thấy ❌ + lý do, gửi lại được |
| 15 | Tài khoản khác mở link ảnh `/api/cusc-idv/v1/image/<số>/id_front/` của hocvien03 | 403 |
| 16 | Cấp thẳng cho tài khoản đã đạt nhưng chưa xác thực (lệnh dưới) | `BI CHAN : CertificateGenerationNotAllowed` |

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

### Bước 3.5. Email chúc mừng (tùy chọn)

Không cấu hình email thì màn hình chúc mừng vẫn chạy, chỉ không có email. Muốn email tới hộp thư thật, dùng máy chủ email thật, ví dụ Gmail với *Mật khẩu ứng dụng* (**không ghi mật khẩu thật vào tài liệu hay repo**):

```bash
tutor config save --set RUN_SMTP=false --set SMTP_HOST=smtp.gmail.com --set SMTP_PORT=587 --set SMTP_USE_TLS=true \
  --set SMTP_USERNAME=<email_gui@gmail.com> --set SMTP_PASSWORD='<MAT_KHAU_UNG_DUNG>' --set CONTACT_EMAIL=<email_gui@gmail.com>
tutor dev restart lms
```

Kiểm tra: `tutor dev logs --tail=300 lms 2>/dev/null | grep -i "chuc mung"`.

---

## 4. Sau mỗi lần build lại image (container LMS bị tạo lại)

`pip install -e` nằm trong container nên mất khi container bị tạo lại (`tutor images build`, `tutor dev launch`, `tutor mounts add/remove`, nâng cấp Tutor). `tutor dev restart lms` thì không mất. Dấu hiệu: `/api/cusc-idv/...` báo 404 hoặc LMS lỗi `No module named 'cusc_idv'`.

```bash
bash ~/cusc-openedx/scripts/cai_lai_sau_build.sh
```

LMS không khởi động được (`service "lms" is not running`) vì thiếu `cusc_idv`: tạm tắt plugin, cài lại, bật lại:

```bash
tutor plugins disable cusc_idv && tutor config save && tutor dev start -d lms
bash ~/cusc-openedx/scripts/cai_lai_sau_build.sh
tutor plugins enable cusc_idv && tutor config save && tutor dev restart lms
```

---

## 5. Cập nhật bản mới

```bash
cd ~/cusc-openedx && git pull && bash scripts/cai_dat.sh --bo-qua-build
```

Bản mới có sửa `cusc-certificate/` thì chạy **không** có `--bo-qua-build` (phải build lại image).

---

## 6. Lỗi thường gặp

| Lỗi / dấu hiệu | Cách sửa |
|---|---|
| `git clone` báo `Authentication failed` | Dùng Personal access token làm mật khẩu, token có quyền đọc repo |
| Build lỗi `Temporary failure in name resolution` / `i/o timeout` | Máy ảo mất mạng: VirtualBox › Devices › Network › bỏ tick rồi tick lại *Connect Network Adapter*; `sudo resolvectl dns enp0s3 1.1.1.1 8.8.8.8`; chạy lại script |
| `[LOI] LMS chua chay sau 5 phut` | `tutor dev logs --tail=80 lms`; có `No module named 'cusc_idv'` thì làm mục 4 |
| `[LOI] LMS chua thay thu muc repo` | `tutor mounts list` phải có `/mnt/cusc-openedx`; `tutor config save && tutor dev start -d lms` rồi chạy lại script |
| Kiểm tra in `THIEU zxing-cpp` | `tutor dev exec lms pip install --target /mnt/cusc-openedx/cusc-idv/vendor "zxing-cpp==3.1.1" && tutor dev restart lms` |
| Script báo `DoesNotExist: User matching query` | Chưa có tài khoản `admin`: `tutor dev do createuser --staff --superuser admin admin@example.com`, chạy lại script |
| Chứng chỉ báo *Cannot Find Certificate* | Khóa chưa kích hoạt chứng chỉ: chạy lại `cau_hinh_khoa.py` cho khóa đó (Bước 2.5) |
| Studio có **2 khối Certificate details** | Xóa khối thứ 2 trong Studio › Certificates (thao tác xóa trên giao diện, giữ khối đang Activate) |
| Trang chủ vẫn trang cũ | `tutor dev restart lms`, xóa cache trình duyệt; chạy lại `trang_chu_catalog.py` |
| Trang Hồ sơ không có khung Xác thực | MFE Hồ sơ chưa mount từ `~/micro-frontend`, hoặc chưa biên dịch xong (đợi ~90 giây); F12 › Console tìm `CUSC IDV` |
| Log MFE Account lỗi biên dịch | Khôi phục: `cp ~/micro-frontend/frontend-app-account/src/index.jsx.bak-cusc-idv ~/micro-frontend/frontend-app-account/src/index.jsx && tutor dev restart account` |
| Bấm nút thấy ngay "đã được cấp" | Tài khoản đã có chứng chỉ từ trước: đúng thiết kế, test bằng tài khoản mới |
| Bấm nút báo "chưa đạt" dù đã test nhanh | Đã làm bài sau test nhanh, chạy lại Bước 3.1 |
| Trình duyệt chặn camera | Bước 2.4 |
| Không nhận email chúc mừng | Chưa có máy chủ email thật, Bước 3.5 |
| Khóa mới không hiện trên Catalog | `tutor dev exec cms ./manage.py cms reindex_course <mã khóa>`; ngày bắt đầu phải ở quá khứ |

---

## 7. Đường dẫn và dữ liệu

| Cái gì | Ở đâu |
|---|---|
| Trang xác thực (học viên) | `http://local.openedx.io:8000/api/cusc-idv/xac-thuc/` |
| Trang duyệt (Giáo vụ) | `http://local.openedx.io:8000/api/cusc-idv/duyet/` |
| Quản lý phôi (admin) | `http://local.openedx.io:8000/admin/cusc_cert/mauphoi/` |
| Template chứng chỉ (admin) | `http://local.openedx.io:8000/admin/certificates/certificatetemplate/` |
| Ảnh CCCD trên máy ảo | `~/.local/share/tutor/data/lms/cusc_idv_private/u0000nn_<tài khoản>/HS-0000xx_mat-truoc.jpg` (`_mat-sau`, `_chan-dung`), mỗi ảnh thu nhỏ ≤ 2000 px, thường < 1 MB |
| Ảnh CCCD trong container LMS | `/openedx/data/cusc_idv_private/` |
| Code (máy ảo = container LMS) | `~/cusc-openedx` = `/mnt/cusc-openedx` |
| Plugin Tutor | `$(tutor plugins printroot)/cusc_certificate.py`, `cusc_certificate_templates/`, `cusc_idv.yml` |
| Sao lưu do script tạo | `~/cusc_sao_luu_<ngày giờ>/`, MFE: `src/index.jsx.bak-cusc-idv`, `src/index.jsx.bak-cusc-idv-card` |

Thông số chỉnh trong `cusc_idv.yml` (thêm vào 2 patch, rồi `tutor config save && tutor dev restart lms`): `CUSC_IDV_VALID_DAYS` (hiệu lực xác thực, mặc định 36500 ngày), `CUSC_IDV_STORE_MAX_SIDE` (cạnh ảnh lưu, 2000 px), `CUSC_IDV_MAX_UPLOAD_MB`, `CUSC_IDV_MAX_SUBMISSIONS_PER_DAY` (3), `CUSC_IDV_CONGRATS_EMAIL` (True), `CUSC_IDV_LOGO_URL`.

Sao lưu khi chuyển máy: code lấy lại bằng `git clone`; **database và ảnh CCCD không nằm trong repo**, đi theo snapshot máy ảo hoặc bản sao lưu database.
