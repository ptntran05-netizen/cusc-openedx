# Hướng dẫn cài đặt trên máy ảo: Chứng thực danh tính (CCCD) + Chứng chỉ CUSC

Open edX Verawood · Tutor 22.0.2 · chế độ `tutor dev` · máy ảo VirtualBox Ubuntu, user `ubuntu`

Repo: https://github.com/ptntran05-netizen/cusc-openedx

---

## Đọc trước

### Cài xong bạn có gì

| # | Ai | Việc |
|---|---|---|
| 1 | Học viên | Học xong, đạt điểm, bấm **🎓 Cấp chứng chỉ** ở cuối khóa |
| 2 | Hệ thống | Chưa xác thực CCCD thì **chuyển sang trang xác thực**, chưa cấp chứng chỉ |
| 3 | Học viên | Tải ảnh 2 mặt CCCD (hệ thống đọc mã QR), nhập số điện thoại, chụp chân dung, gửi hồ sơ (có mã hồ sơ `HS-000001`) |
| 4 | Giáo vụ | Mở trang duyệt, xem hồ sơ, bấm **Duyệt** |
| 5 | Hệ thống | Tự cấp chứng chỉ cho các khóa học viên đã đạt; họ tên in theo CCCD; gửi email chúc mừng |
| 6 | Học viên | Thấy màn hình **🎉 Chúc mừng**, mở chứng chỉ phôi **CUSC 2026** có mã QR xác thực, tải PNG/PDF, chia sẻ |

Ngoài ra:
- **Xác thực 1 lần** dùng cho mọi khóa sau. Học viên có thể xác thực **trước khi học** (chương *Bắt đầu* đầu khóa, hoặc khung *Xác thực danh tính* trên trang Hồ sơ).
- Mọi cách cấp chứng chỉ đều bị chặn nếu chưa xác thực.
- Trang chủ chuyển sang trang Catalog (cổng 1998).

### Điều kiện trước khi cài

Máy ảo đã làm xong các giai đoạn trước của dự án: **cài Open edX (Tutor 22.0.2, `tutor dev`), Theme, Homepage**. Repo này **không** cài lại các phần đó.

| Cần có | Ghi chú |
|---|---|
| Máy ảo Ubuntu, `tutor dev` đang chạy | Trình duyệt trên máy test mở được `http://local.openedx.io:8000` |
| Tài khoản quản trị `admin` (superuser) | Chưa có thì script sẽ hỏi để tạo |
| Khóa Demo `course-v1:OpenedX+DemoX+DemoCourse` | Không bắt buộc; không có thì các bước cho DemoX tự bỏ qua |
| Ổ Windows chứa máy ảo trống **trên 20 GB** | Build image ghi thêm nhiều dữ liệu |
| Máy ảo có Internet | Để build image và tải thư viện đọc QR |
| (Tùy chọn) Giao diện MFE trong `~/micro-frontend` đã `tutor mounts add` | Để có khung *Xác thực danh tính* trên trang Hồ sơ/Tài khoản |

### Quy ước

- Mỗi khung code là **một lần copy**: copy nguyên khung, dán vào terminal máy ảo. Khung `text` là để dán vào trình duyệt.
- Mỗi bước có **Mục đích**, **lệnh** và **Kết quả đúng**. Kết quả khác thì dừng lại, tra **Phần 9**.
- Tài liệu **không ghi mật khẩu thật**. Lệnh `createuser` sẽ hỏi mật khẩu, bạn tự đặt (gõ không hiện chữ là bình thường).
- `giaovu1`, `hocvien03` là **tài khoản test**.
- **Trình duyệt:** cửa sổ thường chỉ đăng nhập **admin/Giáo vụ**; học viên dùng **cửa sổ ẩn danh** (Ctrl+Shift+N) để không lẫn đăng nhập.

### ⚠️ Các bước XÓA

- **Không có bước nào dùng `rm -rf`** hay xóa file/thư mục trên máy ảo.
- File bị ghi đè được sao lưu trước: vào `~/cusc_sao_luu_<ngày giờ>/` (plugin Tutor), `src/index.jsx.bak-cusc-idv` và `src/index.jsx.bak-cusc-idv-card` (MFE).
- Template chứng chỉ cũ chỉ bị **bỏ tick Is active**, không bị xóa.
- Thao tác xóa duy nhất là trên giao diện Studio, **chỉ khi bị trùng** khối Certificate details (Phần 9).

### Thời gian

Khoảng 30–60 phút, phần lớn là chờ build image.

---

## Mục lục

- Phần 0. Kiểm tra máy (chỉ đọc)
- Phần 1. Chụp snapshot
- Phần 2. Tải repo về máy ảo
- Phần 3. Chạy cài đặt tự động
- Phần 4. Tài khoản Giáo vụ
- Phần 5. Cho phép camera trên trình duyệt
- Phần 6. Kiểm thử
- Phần 7. Khóa học khác
- Phần 8. Sau khi tắt máy, build lại, cập nhật bản mới
- Phần 9. Lỗi thường gặp
- Phụ lục. Script đã thay đổi gì, đường dẫn, dữ liệu

---

## Phần 0. Kiểm tra máy (chỉ đọc)

### Bước 0.1. Tutor và các dịch vụ

**Mục đích:** Xác nhận đúng phiên bản và Open edX đang chạy.

```bash
tutor --version && tutor dev dc ps
```

**Kết quả đúng:** `tutor, version 22.0.2`; các dịch vụ `lms`, `cms`, `mysql`, `mfe`... có cột STATUS là `Up`. Chưa chạy thì `tutor dev start -d` rồi kiểm tra lại.

### Bước 0.2. Plugin Tutor hiện có

**Mục đích:** Biết máy đã từng cài phần chứng chỉ/xác thực chưa.

```bash
tutor plugins list && ls "$(tutor plugins printroot)"
```

**Kết quả đúng:** có `mfe` ở trạng thái `enabled`. Máy mới thì **chưa có** `cusc_certificate`, `cusc_idv`. Nếu đã có thì máy này đã cài trước đó, vẫn cài đè được (script sao lưu file cũ), nhưng **phải chụp snapshot trước** (Phần 1).

### Bước 0.3. Tài khoản admin và khóa học

```bash
tutor dev exec -T lms ./manage.py lms shell -c "from django.contrib.auth import get_user_model as G; from openedx.core.djangoapps.content.course_overviews.models import CourseOverview as C; print('ADMIN:', G().objects.filter(username='admin', is_superuser=True).exists()); [print('KHOA :', c.id, '|', c.display_name) for c in C.objects.all()]" 2>/dev/null
```

**Kết quả đúng:** `ADMIN: True` và danh sách khóa (thường có `course-v1:OpenedX+DemoX+DemoCourse`). `ADMIN: False` cũng được, Phần 3 sẽ hỏi tạo.

### Bước 0.4. Giao diện MFE đang mount

```bash
tutor mounts list; ls ~/micro-frontend 2>/dev/null
```

**Kết quả đúng:** nếu có `frontend-app-profile` / `frontend-app-account` trong cả 2 danh sách thì script sẽ gắn khung *Xác thực danh tính* vào trang Hồ sơ/Tài khoản. Không có thì bỏ qua, các phần khác vẫn chạy đủ.

### Bước 0.5. Mạng và ổ đĩa

**Mục đích:** Build cần mạng và chỗ trống. Lệnh DNS mất tác dụng sau mỗi lần tắt máy nên luôn chạy kèm.

```bash
sudo resolvectl dns enp0s3 1.1.1.1 8.8.8.8; ping -c 2 1.1.1.1 && ping -c 2 github.com && df -h ~
```

**Kết quả đúng:** cả 2 lệnh `ping` có `0% packet loss`; cột `Avail` của ổ `/` còn trên 10 GB.

---

## Phần 1. Chụp snapshot

**Mục đích:** Có điểm quay lại nếu cài lỗi.

1. Trong máy ảo:

```bash
sudo shutdown -h now
```

2. VirtualBox → chọn máy → **Snapshots** → **Take** → đặt tên `TruocCai_IDV_ChungChi` → OK.
3. Bật lại máy ảo, mở terminal, khởi động Open edX:

```bash
sudo resolvectl dns enp0s3 1.1.1.1 8.8.8.8; tutor dev start -d
```

**Kết quả đúng:** snapshot hiện trong danh sách; `tutor dev start -d` chạy không lỗi.

---

## Phần 2. Tải repo về máy ảo

### Bước 2.1. Cài git (nếu chưa có)

```bash
command -v git || (sudo apt-get update && sudo apt-get install -y git)
```

**Kết quả đúng:** in ra đường dẫn `/usr/bin/git`, hoặc cài xong không lỗi.

### Bước 2.2. Clone repo

**Mục đích:** Tải toàn bộ code, phôi, script về `~/cusc-openedx`.

```bash
git clone https://github.com/ptntran05-netizen/cusc-openedx.git ~/cusc-openedx && ls ~/cusc-openedx
```

**Kết quả đúng:** thấy `HUONG_DAN_CAI_DAT_MAY_AO.md  README.md  cusc-certificate  cusc-idv  docs  phoi  scripts  tutor-plugins`.

- Báo `destination path ... already exists`: đã clone trước đó, dùng `cd ~/cusc-openedx && git pull` để lấy bản mới.
- Repo chuyển sang Private thì lệnh hỏi **Username** (tài khoản GitHub) và **Password** = *Personal access token* (GitHub → Settings → Developer settings → Personal access tokens), không phải mật khẩu GitHub. Không lưu token vào file nào trong repo.

### Bước 2.3. Kiểm tra đủ file

```bash
cd ~/cusc-openedx && git log --oneline -1 && git ls-files | wc -l && ls cusc-idv/cusc_idv/migrations phoi
```

**Kết quả đúng:** có mã commit mới nhất; số file khoảng 85; thấy 4 migration `0001`…`0004` và 5 file trong `phoi/` (`cusc_phoi_2026_en.jpg`, `cusc_phoi_chung_plugin.html`, `vi_tri_phoi_cusc_2026.json`, 2 ảnh `MauKetQua_...png`).

---

## Phần 3. Chạy cài đặt tự động

### Bước 3.1. Chạy script

**Mục đích:** Cài cả 2 plugin và cấu hình toàn bộ. Có thêm khóa test *Lập Trình Căn Bản* để thử nhanh (bỏ `--khoa-test` nếu không cần). Log được lưu vào `~/cusc_cai_dat.log` để gửi khi cần hỗ trợ.

```bash
sudo resolvectl dns enp0s3 1.1.1.1 8.8.8.8; bash ~/cusc-openedx/scripts/cai_dat.sh --khoa-test 2>&1 | tee ~/cusc_cai_dat.log
```

- Bước build image chạy **10–30 phút**, màn hình chạy chữ liên tục là bình thường, **không tắt terminal**.
- Nếu máy chưa có tài khoản `admin`, script dừng lại hỏi mật khẩu: tự đặt, gõ 2 lần.
- Chạy lại nhiều lần không sao (bị ngắt giữa chừng thì chạy lại đúng lệnh trên).
- Đã build plugin chứng chỉ trước đó thì thêm `--bo-qua-build` để bỏ qua bước build.

### Bước 3.2. Đối chiếu kết quả từng bước

Script in tiêu đề `=================== BUOC n: ... ===================` trước mỗi bước:

| Bước | Việc | Kết quả đúng (dòng in ra) |
|---|---|---|
| 1 | Kiểm tra máy | `[OK] Repo: ... | Thu muc plugin Tutor: ... | LMS: http://local.openedx.io:8000` |
| 2 | Chép plugin chứng chỉ, bật `cusc_certificate`, gắn repo vào LMS (`/mnt/cusc-openedx`) | `[OK] Da chep plugin...`, `[OK] Da gan ...` |
| 3 | Build image `openedx-dev`, khởi động | Build kết thúc không có `ERROR`; `[OK] LMS da phan hoi` hoặc `[OK] LMS da chay` |
| 4 | Cài `cusc-idv`, thư viện đọc QR, tạo bảng | `Successfully installed cusc-idv-0.6.3`, `zxing-cpp OK`, các dòng `Applying cusc_cert...`/`cusc_idv... OK` hoặc `No migrations to apply` |
| 5 | Bật bắt buộc xác thực, tên hệ thống CUSC Academy | `[OK] LMS da chay (http 302)` |
| 6 | Phôi CUSC 2026 + template chứng chỉ | `PHOI | TAO MOI cusc-2026, phien ban 1` (hoặc `DA CO`); 2 dòng `TEMPLATE | ... | trang xac minh: True` |
| 7 | Cấu hình chứng chỉ khóa DemoX | `KHOA | course-v1:OpenedX+DemoX+DemoCourse | ... | honor: ...` (không có DemoX: `BO QUA`) |
| 8 | Khóa test | `TO CHUC | CUSC`, `KHOA | TAO MOI course-v1:CUSC+TEST02+2026`, `DA PUBLISH`, `DA DUA VAO TIM KIEM` |
| 9 | Nút Cấp chứng chỉ cuối khóa DemoX | `TAO MOI | ... | chuong "Hoan thanh > Nhan chung chi"` hoặc `DA CO NUT` |
| 10 | Chương Bắt đầu đầu khóa | `TAO MOI | ... | chuong "Bat dau" o vi tri dau tien` hoặc `DA CO` |
| 11 | Trang chủ chuyển Catalog | `TRANG CHU| site ... | catalog: http://apps.local.openedx.io:1998/catalog/`, `da xoa cache` |
| 12 | Giao diện MFE | `OK` / `DA CO` cho `frontend-app-profile`, `frontend-app-account`, rồi `[OK] Da khoi dong lai MFE` (không mount MFE thì `BO QUA`, không sao) |
| 13 | Kiểm tra tổng thể | xem bảng dưới |

**Bảng kiểm tra tổng thể (Bước 13):**

| Dòng | Phải thấy |
|---|---|
| `1 PHIEN BAN` | `0.6.3` |
| `2 MIGRATION` | 4 tên: `0001_initial`, `0002_phone_number`, `0003_phone_e164`, `0004_v06_ten_anh_chuc_mung` |
| `3 THONG SO` | `hieu luc 36500 ngay | anh luu 2000 px` |
| `6 EMAIL CHUC MUNG` | `da noi` |
| `7 KHOA ...` | mỗi khóa có `chuong Bat dau: True | nut Cap CC: True` (khóa không chạy script thì `False`) |
| `8 TRANG CHU` | `Catalog` |
| `/api/cusc-idv/xac-thuc/ ->` | `302` (chưa đăng nhập thì chuyển sang trang đăng nhập) |
| `/ ->` | `302 http://apps.local.openedx.io:1998/catalog/` |

Cuối cùng là khung `XONG.` Có dòng `[LOI]` hoặc `Traceback` thì tra **Phần 9**.

### Bước 3.3. Xem nhanh trên trình duyệt

Mở bằng cửa sổ thường, đăng nhập `admin`:

| Mở | Phải thấy |
|---|---|
| `http://local.openedx.io:8000` | Tự chuyển sang trang Catalog |
| `http://local.openedx.io:8000/admin/cusc_cert/mauphoi/` | Mẫu phôi `cusc-2026`, Phôi mặc định ✓ |
| `http://local.openedx.io:8000/admin/certificates/certificatetemplate/` | 2 template CUSC (honor, verified) đang Is active |
| `http://local.openedx.io:8000/api/cusc-idv/xac-thuc/` | Trang *Xác thực danh tính*, đầu trang có logo và menu giống hệ thống |

**Snapshot:** tắt máy, chụp `CUSC_IDV_ChungChi_OK`.

---

## Phần 4. Tài khoản Giáo vụ

**Mục đích:** Tạo người duyệt hồ sơ CCCD (TÀI KHOẢN TEST). Đã có tài khoản thì bỏ qua lệnh 1.

```bash
tutor dev do createuser giaovu1 giaovu1@example.com
```

```bash
tutor dev exec lms ./manage.py lms cusc_idv_giaovu add giaovu1 && tutor dev exec lms ./manage.py lms cusc_idv_giaovu list
```

**Kết quả đúng:** lệnh 2 in `Nhom 'Giáo vụ': giaovu1`. Trang duyệt: `http://local.openedx.io:8000/api/cusc-idv/duyet/`. Tài khoản `admin` (superuser) cũng duyệt được.

---

## Phần 5. Cho phép camera trên trình duyệt

Trang chạy `http://` (chưa HTTPS) nên trình duyệt chặn camera chụp chân dung. Làm trên **máy tính của người test** (Windows), không phải trong máy ảo. Máy chủ có HTTPS thì bỏ qua.

1. Mở `chrome://flags` (Edge: `edge://flags`), ô tìm kiếm gõ `insecure`.
2. Mục **Insecure origins treated as secure**, nhập:

```text
http://local.openedx.io:8000,http://apps.local.openedx.io:1997
```

3. Chọn **Enabled**, bấm **Relaunch**.

**Kết quả đúng:** ở trang xác thực bấm **Bật camera** thì trình duyệt hỏi quyền; cho phép thì thấy hình.

---

## Phần 6. Kiểm thử

Dùng **tài khoản mới** (chưa có chứng chỉ, chưa xác thực). Học viên ở **cửa sổ ẩn danh**, admin/Giáo vụ ở cửa sổ thường. Ảnh CCCD test **không dùng CCCD thật của người khác**; mỗi CCCD chỉ gắn được với 1 tài khoản.

### Bước 6.1. Tạo học viên test (TÀI KHOẢN TEST)

```bash
tutor dev do createuser hocvien03 hocvien03@example.com
```

### Bước 6.2. Cho học viên đạt khóa mà không cần học

**Mục đích:** Ghi điểm 100% và ghi danh `honor`. **Chỉ dùng cho tài khoản test.** Test nhiều tài khoản: `['hocvien03', 'hocvien04']`.

```bash
{ echo "DS_TAI_KHOAN_CHON = ['hocvien03']"; cat ~/cusc-openedx/scripts/test_nhanh.py; } | tutor dev exec -T lms ./manage.py lms shell 2>/dev/null
```

**Kết quả đúng:** `TEST NHANH hocvien03 | course-v1:OpenedX+DemoX+DemoCourse | ghi danh: honor | diem: 100 % | dat: True`. Sau đó **đừng làm bài** bằng tài khoản này (điểm sẽ bị tính lại).

Dùng khóa test thay cho DemoX:

```bash
{ echo "DS_TAI_KHOAN_CHON = ['hocvien03']"; echo "KHOA_CHON = 'course-v1:CUSC+TEST02+2026'"; cat ~/cusc-openedx/scripts/test_nhanh.py; } | tutor dev exec -T lms ./manage.py lms shell 2>/dev/null
```

### Bước 6.3. Lệnh xem trạng thái học viên (chạy sau mỗi bước test)

```bash
{ echo "TAI_KHOAN_CHON = 'hocvien03'"; cat ~/cusc-openedx/scripts/trang_thai.py; } | tutor dev exec -T lms ./manage.py lms shell 2>/dev/null
```

| Lúc | Phải thấy |
|---|---|
| Sau Bước 6.2 | `DAT: True`, `HO SO CCCD: None`, `XAC THUC: False`, `CHUNG CHI: None` |
| Sau khi học viên gửi CCCD | `HO SO CCCD: HS-0000xx pending`, `CHUNG CHI: None` |
| Sau khi Giáo vụ duyệt | `XAC THUC: True`, `CHUNG CHI: downloadable http://local.openedx.io:8000/certificates/...` |

### Bước 6.4. Bộ chặn: chưa xác thực thì không cấp được

**Mục đích:** Thử cấp chứng chỉ trực tiếp cho tài khoản đã đạt nhưng chưa xác thực. Chạy **trước** khi gửi CCCD.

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

**Kết quả đúng:** `BI CHAN : CertificateGenerationNotAllowed - ...chưa xác minh danh tính (CCCD).` Ra `KET QUA : False` là tài khoản chưa đạt, chạy lại Bước 6.2.

### Bước 6.5. Test toàn bộ luồng

Link nút (dùng thay cho bấm nút trong khóa): `http://local.openedx.io:8000/api/cusc-idv/chung-chi/?khoa=course-v1:OpenedX+DemoX+DemoCourse`

| # | Ai | Thao tác | Kết quả đúng |
|---|---|---|---|
| 1 | hocvien03 | Đăng nhập (ẩn danh), vào khóa: chương đầu **Bắt đầu** | Khung 🪪 "Để nhận chứng chỉ… bạn cần xác thực danh tính", nút **Xác thực ngay** |
| 2 | hocvien03 | Chương cuối **Hoàn thành › Nhận chứng chỉ**, bấm **🎓 Cấp chứng chỉ** | **Tự chuyển** sang `/api/cusc-idv/xac-thuc/?khoa=...` |
| 3 | hocvien03 | Mục 1: tải ảnh mặt trước CCCD (có QR) và mặt sau | "✓ Đã đọc thông tin từ mã QR"; mục 2 tự điền họ tên, số CCCD, ngày sinh |
| 4 | hocvien03 | Mục 3: số điện thoại `0912345678` | Viền xanh, "Số điện thoại hợp lệ: +84912345678" |
| 5 | hocvien03 | Mục 4: **Bật camera**, **Chụp ảnh** | Đếm 3-2-1, hiện ảnh chân dung |
| 6 | hocvien03 | Mục 5: tích đồng ý, **Gửi hồ sơ xác thực** | "⏳ Hồ sơ đang chờ duyệt", có mã hồ sơ `HS-0000xx` |
| 7 | giaovu1 | Mở trang duyệt, ô tìm kiếm gõ `HS-0000xx` (hoặc `0912`) | Ra hồ sơ hocvien03, trạng thái Chờ duyệt |
| 8 | giaovu1 | Mở hồ sơ, xem 3 ảnh và thông tin, bấm **✅ Duyệt hồ sơ** | Đã duyệt; có Mã hồ sơ, ID tài khoản, thư mục ảnh `cusc_idv_private/u0000nn_hocvien03/`; email trên 1 dòng |
| 9 | hocvien03 | Bấm lại nút Cấp chứng chỉ | **🎉 Chúc mừng <họ tên>!** + pháo giấy (lần đầu), nút **Xem chứng chỉ**, **Sao chép link chia sẻ** |
| 10 | hocvien03 | **Xem chứng chỉ**, Ctrl+F5 | Giống ảnh `phoi/MauKetQua_TrangXacMinh.png`: dải xanh **Chứng chỉ hợp lệ** (…CUSC Academy), phôi CUSC 2026 có **họ tên theo CCCD**, mã QR, 4 nút **Tải PNG**, **Tải PDF**, **Facebook**, **Sao chép**, khung **Thông tin xác minh** |
| 11 | hocvien03 | Quét QR bằng điện thoại; bấm **Tải PDF** | QR mở đúng link chứng chỉ; PDF 1 trang A4 ngang |
| 12 | hocvien03 | Trang Hồ sơ của mình | Khung ✅ **Đã xác thực** bên dưới phần thông tin hồ sơ; **Xem chi tiết** → mục *Hồ sơ của bạn*, ảnh khóa 🔒, **👁 Hiện ảnh** / **🙈 Ẩn ảnh** |
| 13 | hocvien03 | Vào lại chương **Bắt đầu** | ✅ "Bạn đã xác thực danh tính (mã hồ sơ HS-0000xx)" |
| 14 | hocvien03 | Ghi danh khóa test, Bước 6.2 với khóa test, bấm Cấp chứng chỉ | Nhận chứng chỉ ngay, **không** xác thực lại |

### Bước 6.6. Các trường hợp bị chặn

| # | Thao tác | Kết quả đúng |
|---|---|---|
| 15 | Tài khoản thường (không phải Giáo vụ) mở `/api/cusc-idv/duyet/` | Không có quyền (403) |
| 16 | Tài khoản khác gửi trùng số CCCD đã duyệt | Bị từ chối |
| 17 | CCCD có ngày sinh dưới 16 tuổi | Bị từ chối |
| 18 | Gửi quá 3 hồ sơ trong 1 ngày | Bị từ chối, báo vượt số lần nộp |
| 19 | Số điện thoại `0112345678` | Viền đỏ, không gửi được |
| 20 | Mở `http://local.openedx.io:8000/verify_student/start-flow/` (luồng cũ) | Tự chuyển sang trang xác thực CUSC |
| 21 | Giáo vụ bấm **Từ chối** kèm lý do | Học viên thấy ❌ + lý do, gửi lại được |
| 22 | Tài khoản khác dán link ảnh `.../api/cusc-idv/v1/image/<số>/id_front/` của hocvien03 | *"Bạn không có quyền xem ảnh CCCD."* (403) |
| 23 | Tài khoản **đã có chứng chỉ từ trước** bấm nút | Hiện ngay "đã được cấp" (đúng thiết kế) |

### Bước 6.7. Ảnh CCCD đã lưu

```bash
ls -lh ~/.local/share/tutor/data/lms/cusc_idv_private/*hocvien03*/ && df -h ~/.local/share/tutor/data/lms
```

**Kết quả đúng:** thư mục `u0000nn_hocvien03` có 3 file `HS-0000xx_mat-truoc.jpg`, `HS-0000xx_mat-sau.jpg`, `HS-0000xx_chan-dung.jpg`, mỗi file dưới ~1 MB. Thêm `sudo` nếu báo `Permission denied`.

### Bước 6.8. Email chúc mừng (tùy chọn)

Không cấu hình email thì màn hình chúc mừng vẫn chạy, chỉ không có email. Kiểm tra log:

```bash
tutor dev logs --tail=300 lms 2>/dev/null | grep -i "chuc mung"
```

Log `KHONG gui duoc email` là máy ảo chưa có máy chủ email thật. Muốn email tới hộp thư thật, dùng ví dụ Gmail với *Mật khẩu ứng dụng*. Thay phần trong `< >` bằng thông tin của bạn, **không ghi mật khẩu thật vào tài liệu hay repo**:

```bash
tutor config save --set RUN_SMTP=false --set SMTP_HOST=smtp.gmail.com --set SMTP_PORT=587 --set SMTP_USE_TLS=true \
  --set SMTP_USERNAME=<email_gui@gmail.com> --set SMTP_PASSWORD='<MAT_KHAU_UNG_DUNG>' --set CONTACT_EMAIL=<email_gui@gmail.com>
tutor dev restart lms
```

**Snapshot:** tắt máy, chụp `ChungChi_IDV_HoanChinh`.

---

## Phần 7. Khóa học khác

**Mục đích:** Thêm cấu hình chứng chỉ (honor, người ký, đơn vị, thời lượng), nút Cấp chứng chỉ và chương Bắt đầu cho một khóa khác. Đổi mã khóa ở dòng đầu.

```bash
K="course-v1:TOCHUC+MA+DOT"
for f in cau_hinh_khoa them_nut_cap_chung_chi them_chuong_bat_dau; do
  { echo "DS_KHOA_CHON = ['$K']"; cat ~/cusc-openedx/scripts/$f.py; } | tutor dev exec -T cms ./manage.py cms shell 2>/dev/null
done
```

**Kết quả đúng:** 3 dòng `KHOA | ...`, `TAO MOI | ... Hoan thanh ...`, `TAO MOI | ... Bat dau ...` (đã có thì `DA CO`).

- Muốn đổi người ký, đơn vị đào tạo, thời lượng: sửa `NGUOI_KY`, `OVERRIDES` ở đầu file `scripts/cau_hinh_khoa.py`, hoặc sửa trong Studio (Certificates, Advanced settings).
- Máy chủ thật có tên miền khác: sửa `LMS_URL` trong `scripts/them_nut_cap_chung_chi.py` và link trong `scripts/them_chuong_bat_dau.py`.

---

## Phần 8. Sau khi tắt máy, build lại, cập nhật bản mới

### Sau mỗi lần bật lại máy ảo

```bash
sudo resolvectl dns enp0s3 1.1.1.1 8.8.8.8; tutor dev start -d
```

Mọi thứ đã cài vẫn còn.

### Sau khi build lại image hoặc container LMS bị tạo lại

`cusc-idv` được cài **bên trong container LMS**, nên mất khi container bị tạo lại. Các thao tác làm tạo lại container: `tutor images build openedx-dev`, `tutor dev launch`, `tutor mounts add/remove`, nâng cấp Tutor. Còn `tutor dev restart lms` thì không làm mất.

Dấu hiệu: `/api/cusc-idv/...` báo 404, hoặc log LMS có `No module named 'cusc_idv'`.

```bash
bash ~/cusc-openedx/scripts/cai_lai_sau_build.sh
```

**Kết quả đúng:** `[OK] ...` và `zxing-cpp OK`.

Nếu LMS không khởi động được (`service "lms" is not running`) vì thiếu `cusc_idv`, tạm tắt plugin, cài lại rồi bật lại:

```bash
tutor plugins disable cusc_idv && tutor config save && tutor dev start -d lms
bash ~/cusc-openedx/scripts/cai_lai_sau_build.sh
tutor plugins enable cusc_idv && tutor config save && tutor dev restart lms
```

### Cập nhật khi repo có bản mới

Chụp snapshot trước, rồi:

```bash
cd ~/cusc-openedx && git pull && bash scripts/cai_dat.sh --bo-qua-build 2>&1 | tee ~/cusc_cap_nhat.log
```

Nếu bản mới có sửa thư mục `cusc-certificate/` thì chạy **không** có `--bo-qua-build` (phải build lại image).

---

## Phần 9. Lỗi thường gặp

| Lỗi / dấu hiệu | Nguyên nhân | Cách sửa |
|---|---|---|
| `git clone` báo `Authentication failed` | Repo Private, dùng mật khẩu GitHub | Dùng Personal access token làm mật khẩu |
| Build lỗi `pip install` (`exit code: 2`), `Temporary failure in name resolution`, `i/o timeout` | Máy ảo mất mạng/DNS | `ping -c 2 1.1.1.1`. Mất mạng: VirtualBox › Devices › Network › Network Adapter 1 › bỏ tick rồi tick lại **Connect Network Adapter**; `sudo resolvectl dns enp0s3 1.1.1.1 8.8.8.8`; chạy lại Bước 3.1 |
| VirtualBox tạm dừng máy, `VERR_DISK_FULL` | Ổ Windows đầy | Giải phóng chỗ trên Windows → Machine → bỏ **Pause** → chạy lại Bước 3.1 |
| `[LOI] Khong tim thay lenh tutor` | Terminal chưa nạp môi trường Tutor | Mở terminal mới (hoặc kích hoạt môi trường đã dùng khi cài Tutor ở GĐ1), chạy lại |
| `[LOI] LMS chua chay sau 5 phut` | LMS lỗi khi khởi động | `tutor dev logs --tail=80 lms`; có `No module named 'cusc_idv'` thì làm Phần 8 (LMS không khởi động được) |
| `[LOI] LMS chua thay thu muc repo` | Mount chưa áp dụng | `tutor mounts list` phải có `/mnt/cusc-openedx`; `tutor config save && tutor dev start -d lms`; chạy lại Bước 3.1 |
| Kiểm tra in `THIEU zxing-cpp` | Chưa tải được thư viện đọc QR | `tutor dev exec lms pip install --target /mnt/cusc-openedx/cusc-idv/vendor "zxing-cpp==3.1.1" && tutor dev restart lms` |
| `DoesNotExist: User matching query` | Chưa có tài khoản `admin` | `tutor dev do createuser --staff --superuser admin admin@example.com`, chạy lại Bước 3.1 |
| Bước 7 in `CANH BAO ... khoi Certificate details` | Khóa có 2 cấu hình chứng chỉ | Studio › khóa › Settings › Certificates: **xóa khối thứ 2** (thao tác xóa trên giao diện), giữ khối đang Activate |
| Chứng chỉ báo **Cannot Find Certificate** | Khóa chưa kích hoạt chứng chỉ | Phần 7 cho khóa đó |
| Chứng chỉ có chữ nhưng **nền trắng** | Ảnh phôi chưa tải | Chạy lại Bước 3.1 (bước 6 tạo lại phôi), Ctrl+F5 |
| Trang chứng chỉ **không có** dải xanh, 4 nút | Đang mở Preview trong Studio / template cũ còn bật | Mở chứng chỉ thật của học viên; kiểm tra Bước 3.3 (chỉ 2 template CUSC Is active) |
| Trang chủ vẫn trang cũ | Cache | `tutor dev restart lms`, Ctrl+F5; chạy lại Bước 3.1 |
| Bấm nút thấy ngay **"đã được cấp"** | Tài khoản đã có chứng chỉ từ trước | Đúng thiết kế; test bằng tài khoản mới |
| Bấm nút báo **"chưa đạt"** dù đã test nhanh | Đã làm bài sau test nhanh nên điểm bị tính lại | Chạy lại Bước 6.2 |
| Duyệt báo **trùng CCCD** | CCCD đã gắn với tài khoản khác | Dùng CCCD test khác |
| Quét QR không đọc được dù `zxing-cpp OK` | Ảnh mờ, lóa, QR bị che/nhỏ | Chụp lại mặt trước, rõ mã QR |
| Trình duyệt **chặn camera** | Trang chạy http | Phần 5 |
| Camera báo **đã từ chối quyền** | Lỡ bấm Chặn | Ổ khóa trên thanh địa chỉ → Camera → Cho phép → tải lại |
| Trang xác thực mở **lọt trong khung** bài học | Nút tự thêm tay thiếu `target="_top"` | Dùng Phần 7 để thêm nút, hoặc thêm `target="_top"` vào thẻ `<a>` |
| Trang Hồ sơ **không có khung** Xác thực danh tính | MFE Hồ sơ chưa mount / chưa biên dịch xong / đang xem hồ sơ người khác | Đợi ~90 giây, Ctrl+F5; Bước 0.4; F12 › Console tìm `CUSC IDV` |
| Log MFE Account lỗi biên dịch sau khi cài | `index.jsx` khác cấu trúc | Khôi phục: `cp ~/micro-frontend/frontend-app-account/src/index.jsx.bak-cusc-idv ~/micro-frontend/frontend-app-account/src/index.jsx && tutor dev restart account` |
| Giáo vụ mở `/duyet/` bị **403** | Chưa vào nhóm Giáo vụ | Phần 4 |
| Khóa mới **không hiện trên Catalog** | Chưa vào bộ tìm kiếm / ngày bắt đầu ở tương lai | `tutor dev exec cms ./manage.py cms reindex_course <mã khóa>`; Studio › Schedule & details đặt ngày bắt đầu ở quá khứ |
| Không nhận email chúc mừng | Chưa có máy chủ email thật | Bước 6.8 |
| Nhiều tài khoản trên cùng trình duyệt bị lẫn | Cùng cookie đăng nhập | Admin cửa sổ thường, học viên cửa sổ ẩn danh |
| Mọi cách đều lỗi | | VirtualBox › Snapshots › **Restore** `TruocCai_IDV_ChungChi`, gửi file `~/cusc_cai_dat.log` để được hỗ trợ |

---

## Phụ lục

### Script đã thay đổi gì trên máy

| Ở đâu | Thay đổi |
|---|---|
| `$(tutor plugins printroot)/` | Thêm `cusc_certificate.py`, `cusc_certificate_templates/`, `cusc_idv.yml`; bật 2 plugin |
| Cấu hình Tutor | Thêm mount `lms:~/cusc-openedx:/mnt/cusc-openedx`; `PLATFORM_NAME = CUSC Academy` |
| Image `openedx-dev` | Build lại, có gói `cusc-certificate` 2.1.0 |
| Container LMS | `pip install -e` gói `cusc-idv` 0.6.3 |
| `~/cusc-openedx/cusc-idv/vendor/` | Thư viện `zxing-cpp` 3.1.1 |
| Database | Bảng `cusc_cert_*`, `cusc_idv_*`; mẫu phôi `cusc-2026`; 2 template chứng chỉ (template cũ bị bỏ tick Is active); chế độ honor, cấu hình chứng chỉ, nút, chương Bắt đầu cho DemoX; khóa test; Site configuration trang chủ Catalog |
| `~/micro-frontend/frontend-app-profile`, `frontend-app-account` | Thêm thư mục `src/cusc-idv/` và 1 dòng import trong `src/index.jsx` (bản gốc `.bak-cusc-idv-card`); Account: route `/id-verification` chuyển sang trang CUSC (bản gốc `.bak-cusc-idv`) |

### Đường dẫn

| Trang | Link |
|---|---|
| Xác thực danh tính (học viên) | `http://local.openedx.io:8000/api/cusc-idv/xac-thuc/` |
| Duyệt hồ sơ (Giáo vụ) | `http://local.openedx.io:8000/api/cusc-idv/duyet/` |
| Mẫu phôi | `http://local.openedx.io:8000/admin/cusc_cert/mauphoi/` |
| Phiên bản phôi | `http://local.openedx.io:8000/admin/cusc_cert/phienbanphoi/` |
| Template chứng chỉ | `http://local.openedx.io:8000/admin/certificates/certificatetemplate/` |
| Catalog | `http://apps.local.openedx.io:1998/catalog/` |

### Dữ liệu và ảnh CCCD

| Cái gì | Ở đâu |
|---|---|
| Ảnh CCCD (máy ảo) | `~/.local/share/tutor/data/lms/cusc_idv_private/u0000nn_<tài khoản>/HS-0000xx_mat-truoc.jpg` (`_mat-sau`, `_chan-dung`) |
| Ảnh CCCD (trong container LMS) | `/openedx/data/cusc_idv_private/` |
| Dung lượng 1 ảnh | Thu nhỏ còn cạnh dài ≤ 2000 px, JPEG, thường dưới 1 MB; tải lên tối đa `CUSC_IDV_MAX_UPLOAD_MB` |
| Ai xem được ảnh | Chính học viên đó, Giáo vụ, quản trị. Người khác bị 403 |
| Code | `~/cusc-openedx` (máy ảo) = `/mnt/cusc-openedx` (container LMS) |

Repo **chỉ có mã nguồn và phôi**. Database (hồ sơ, chứng chỉ đã cấp) và ảnh CCCD **không** nằm trong repo; khi chuyển máy, mang theo bằng snapshot/file nén máy ảo hoặc bản sao lưu database. **Không bao giờ** đưa ảnh CCCD, dữ liệu học viên, mật khẩu lên GitHub.

### Thông số chỉnh được

Thêm vào **cả 2 patch** trong `$(tutor plugins printroot)/cusc_idv.yml`, rồi `tutor config save && tutor dev restart lms`:

| Thông số | Mặc định | Ý nghĩa |
|---|---|---|
| `CUSC_IDV_VALID_DAYS` | `36500` | Số ngày xác thực có hiệu lực (100 năm = xác thực 1 lần) |
| `CUSC_IDV_STORE_MAX_SIDE` | `2000` | Cạnh dài tối đa (px) của ảnh khi lưu |
| `CUSC_IDV_MAX_SUBMISSIONS_PER_DAY` | `3` | Số lần nộp hồ sơ tối đa mỗi ngày |
| `CUSC_IDV_REQUIRE_QR` | `True` | Bắt buộc đọc được QR trên CCCD |
| `CUSC_IDV_CONGRATS_EMAIL` | `True` | Gửi email chúc mừng khi có chứng chỉ |
| `CUSC_IDV_LOGO_URL` | (logo MFE) | Link logo ở đầu các trang xác thực |

### Thư viện bên ngoài

`qrcode` 8.2 (BSD, in QR lên chứng chỉ), `zxing-cpp` 3.1.1 (Apache 2.0, đọc QR trên CCCD), `flag-icons` 7.2.3 (MIT, ảnh cờ quốc gia, tải qua CDN).
