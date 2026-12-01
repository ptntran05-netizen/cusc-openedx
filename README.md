# CUSC Open edX: Chứng chỉ + Xác thực danh tính (CCCD)

Bộ cài cho **Open edX Verawood / Tutor 22** (chế độ `tutor dev`):

| Thành phần | Phiên bản | Việc làm |
|---|---|---|
| `cusc-certificate` | 2.1.0 | Phôi chứng chỉ CUSC 2026, mã QR xác thực, trang xác minh (Tải PNG/PDF, chia sẻ), quản lý phôi trong Django Admin |
| `cusc-idv` | 0.6.3 | Xác thực danh tính bằng CCCD (đọc QR, số điện thoại, chụp chân dung), Giáo vụ duyệt, **chưa xác thực thì không cấp chứng chỉ**, xác thực 1 lần dùng cho mọi khóa, mã hồ sơ `HS-000001`, lời chúc mừng + email khi nhận chứng chỉ |

**Luồng:** học viên học xong → bấm **🎓 Cấp chứng chỉ** → hệ thống yêu cầu xác thực CCCD → Giáo vụ duyệt → học viên nhận chứng chỉ theo phôi CUSC 2026 (màn hình 🎉 Chúc mừng).

![Chứng chỉ](phoi/MauKetQua_ChungChi.png)

## Cài đặt nhanh

> Lần đầu cài, làm theo [HUONG_DAN_CAI_DAT_MAY_AO.md](HUONG_DAN_CAI_DAT_MAY_AO.md).

Trên máy ảo đã chạy được `tutor dev` (user `ubuntu`). **Chụp snapshot máy ảo trước khi cài.**

```bash
git clone https://github.com/ptntran05-netizen/cusc-openedx.git ~/cusc-openedx
bash ~/cusc-openedx/scripts/cai_dat.sh --khoa-test
```

- `--khoa-test`: tạo thêm khóa test *Lập Trình Căn Bản* (`course-v1:CUSC+TEST02+2026`) để thử nhanh. Bỏ đi nếu không cần.
- `--bo-qua-build`: bỏ qua bước build image (khi đã build plugin chứng chỉ rồi).
- Chạy lại nhiều lần không sao. Script **không xóa** file nào; file bị ghi đè được sao lưu vào `~/cusc_sao_luu_<ngày giờ>/`.
- Repo đang để **Public**: ai có link đều clone được, không cần đăng nhập. Nếu chuyển sang Private, `git clone` sẽ hỏi tài khoản GitHub và **Personal access token** (không phải mật khẩu GitHub).

**Hướng dẫn từng bước trên máy ảo (đọc trước khi cài): [HUONG_DAN_CAI_DAT_MAY_AO.md](HUONG_DAN_CAI_DAT_MAY_AO.md)**: kiểm tra máy, snapshot, cài, tài khoản Giáo vụ, bật camera, kiểm thử, lỗi thường gặp.

## Cấu trúc repo

```text
cusc-certificate/        plugin Django chứng chỉ (cài vào image qua plugin Tutor)
cusc-idv/                plugin Django xác thực CCCD (cài pip -e trong container LMS)
  trien-khai/mfe/        khung "Xác thực danh tính" cho MFE Hồ sơ/Tài khoản + trang chuyển hướng
tutor-plugins/           cusc_certificate.py, cusc_idv.yml (chép vào `tutor plugins printroot`)
phoi/                    ảnh phôi CUSC 2026, template HTML chứng chỉ, vị trí ô, ảnh mẫu kết quả
scripts/                 cai_dat.sh (cài tự động) và các script Django shell nó gọi
docs/                    bản làm tay đầy đủ (dán từng file code, không dùng script)
```

## Cập nhật khi repo có bản mới

```bash
cd ~/cusc-openedx && git pull
bash scripts/cai_dat.sh --bo-qua-build      # sửa cusc-certificate thì bỏ --bo-qua-build để build lại
```

## Sau mỗi lần build lại image / container LMS bị tạo lại

```bash
bash ~/cusc-openedx/scripts/cai_lai_sau_build.sh
```

## Bảo mật

Repo này **chỉ chứa mã nguồn và phôi**. Không bao giờ commit ảnh CCCD (`cusc_idv_private/`), dữ liệu học viên, database, mật khẩu, mật khẩu ứng dụng Gmail hay file `config.yml` của Tutor. `.gitignore` đã chặn sẵn các thư mục này.

## Thư viện bên ngoài

`qrcode` 8.2 (BSD), `zxing-cpp` 3.1.1 (Apache 2.0, cài lúc chạy vào `cusc-idv/vendor/`), `flag-icons` 7.2.3 (MIT, tải qua CDN).
