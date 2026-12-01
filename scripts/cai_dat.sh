#!/usr/bin/env bash
# =============================================================================
#  CAI DAT CHUNG THUC DANH TINH (cusc-idv 0.6.3) + CHUNG CHI CUSC (cusc-certificate 2.1.0)
#  cho Open edX Verawood / Tutor 22, che do `tutor dev`.
#
#  Cach dung (tren may ao, user ubuntu):
#     git clone https://github.com/ptntran05-netizen/cusc-openedx.git ~/cusc-openedx
#     bash ~/cusc-openedx/scripts/cai_dat.sh                # cai tat ca
#     bash ~/cusc-openedx/scripts/cai_dat.sh --khoa-test    # them khoa test Lap Trinh Can Ban
#     bash ~/cusc-openedx/scripts/cai_dat.sh --bo-qua-build # da build roi, bo qua buoc build image
#
#  Chay lai nhieu lan khong sao. Khong xoa file nao (file bi ghi de duoc sao luu truoc).
#  Nen chup snapshot may ao truoc khi chay.
# =============================================================================
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KHOA_TEST=0
BO_QUA_BUILD=0
for a in "$@"; do
  case "$a" in
    --khoa-test) KHOA_TEST=1 ;;
    --bo-qua-build) BO_QUA_BUILD=1 ;;
    -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
    *) echo "Tham so khong hop le: $a (dung --help)"; exit 1 ;;
  esac
done

SAO_LUU="$HOME/cusc_sao_luu_$(date +%Y%m%d-%H%M%S)"
BUOC=0
buoc() { BUOC=$((BUOC + 1)); echo; echo "=================== BUOC $BUOC: $* ==================="; }
ok()   { echo "  [OK] $*"; }
loi()  { echo "  [LOI] $*" >&2; exit 1; }
sao_luu() {  # sao_luu <duong dan> : chep ban hien tai vao $SAO_LUU truoc khi ghi de
  if [ -e "$1" ]; then mkdir -p "$SAO_LUU"; cp -a "$1" "$SAO_LUU/"; echo "  (da sao luu $1 -> $SAO_LUU/)"; fi
}
lms_shell() { tutor dev exec -T lms ./manage.py lms shell 2>&1 | grep -v -E "objects (could not be|imported)|^  [a-z_.]+\.Historical|^$" || true; }
cms_shell() { tutor dev exec -T cms ./manage.py cms shell 2>&1 | grep -v -E "objects (could not be|imported)|^  [a-z_.]+\.Historical|^$" || true; }

LMS_HOST="$(tutor config printvalue LMS_HOST)"
LMS="${LMS_HOST}:8000"
cho_lms() {  # cho_lms [chi_can_phan_hoi] : cho LMS chay (toi da 5 phut)
  local i code
  for i in $(seq 1 60); do
    code="$(curl -s --resolve "$LMS:127.0.0.1" -o /dev/null -w '%{http_code}' "http://$LMS/login" || true)"
    case "$code" in 200|301|302) ok "LMS da chay (http $code)"; return 0 ;; esac
    if [ "${1:-}" = "chi_can_phan_hoi" ] && [ -n "$code" ] && [ "$code" != "000" ]; then ok "LMS da phan hoi (http $code)"; return 0; fi
    sleep 5
  done
  loi "LMS chua chay sau 5 phut. Xem: tutor dev logs --tail=50 lms"
}

# -----------------------------------------------------------------------------
buoc "Kiem tra may"
command -v tutor >/dev/null || loi "Khong tim thay lenh tutor"
tutor --version
[ -f "$REPO/cusc-idv/setup.py" ] && [ -f "$REPO/cusc-certificate/setup.py" ] || loi "Thu muc repo khong dung: $REPO"
PR="$(tutor plugins printroot)"
ok "Repo: $REPO | Thu muc plugin Tutor: $PR | LMS: http://$LMS"

# -----------------------------------------------------------------------------
buoc "Plugin chung chi cusc-certificate 2.1.0 (chep vao thu muc plugin Tutor)"
DST="$PR/cusc_certificate_templates/cusc_certificate/cusc-certificate"
sao_luu "$PR/cusc_certificate.py"
[ -d "$DST" ] && sao_luu "$PR/cusc_certificate_templates"
mkdir -p "$DST"
cp -a "$REPO/cusc-certificate/." "$DST/"
cp "$REPO/tutor-plugins/cusc_certificate.py" "$PR/cusc_certificate.py"
tutor plugins enable cusc_certificate
tutor config save
ok "Da chep plugin chung chi va bat cusc_certificate"

# Gan repo vao container LMS truoc khi khoi dong (container chi tao lai 1 lan)
if ! tutor mounts list | grep -q "/mnt/cusc-openedx"; then
  tutor mounts add "lms:$REPO:/mnt/cusc-openedx"
fi
tutor config save
ok "Da gan $REPO -> /mnt/cusc-openedx (container LMS)"

# -----------------------------------------------------------------------------
if [ "$BO_QUA_BUILD" -eq 0 ]; then
  buoc "Build image openedx-dev (10-30 phut, can mang)"
  tutor images build openedx-dev
else
  buoc "Bo qua build image (--bo-qua-build)"
fi
tutor dev start -d
cho_lms chi_can_phan_hoi

# Cac script khoa hoc chay bang tai khoan admin
if ! tutor dev exec -T lms ./manage.py lms shell -c "from django.contrib.auth import get_user_model as G; import sys; sys.exit(0 if G().objects.filter(username='admin', is_superuser=True).exists() else 3)" >/dev/null 2>&1; then
  echo "  Chua co tai khoan quan tri 'admin'. Tao ngay (lenh se hoi mat khau, ban tu dat):"
  tutor dev do createuser --staff --superuser admin admin@example.com
fi

# -----------------------------------------------------------------------------
buoc "Cai cusc-idv vao Python cua LMS, thu vien doc QR, tao bang"
tutor dev exec -T lms ls /mnt/cusc-openedx/cusc-idv/setup.py >/dev/null || loi "LMS chua thay thu muc repo /mnt/cusc-openedx"
tutor dev exec -T lms pip install -e /mnt/cusc-openedx/cusc-idv
if ! tutor dev exec -T lms python -c "import cusc_idv.qr as q; assert q._zxing()" >/dev/null 2>&1; then
  tutor dev exec -T lms pip install --target /mnt/cusc-openedx/cusc-idv/vendor "zxing-cpp==3.1.1"
fi
tutor dev exec -T lms python -c "import cusc_idv.qr as q; print('  zxing-cpp OK' if q._zxing() else '  THIEU zxing-cpp')"
tutor dev exec -T lms ./manage.py lms migrate cusc_cert
tutor dev exec -T lms ./manage.py lms migrate cusc_idv

# -----------------------------------------------------------------------------
buoc "Bat bat buoc xac thuc truoc khi cap chung chi (plugin Tutor cusc_idv)"
if [ -f "$PR/cusc_idv.yml" ] && ! cmp -s "$PR/cusc_idv.yml" "$REPO/tutor-plugins/cusc_idv.yml"; then sao_luu "$PR/cusc_idv.yml"; fi
cp "$REPO/tutor-plugins/cusc_idv.yml" "$PR/cusc_idv.yml"
tutor plugins enable cusc_idv
tutor config save --set PLATFORM_NAME="CUSC Academy"
tutor dev restart lms cms
cho_lms

# -----------------------------------------------------------------------------
buoc "Phoi CUSC 2026 + 2 template chung chi (ban co trang xac minh)"
lms_shell < "$REPO/scripts/tao_phoi_template.py"

buoc "Cau hinh chung chi cho khoa DemoX (honor, nguoi ky Director, Overrides)"
cms_shell < "$REPO/scripts/cau_hinh_khoa.py"

if [ "$KHOA_TEST" -eq 1 ]; then
  buoc "Khoa test Lap Trinh Can Ban (course-v1:CUSC+TEST02+2026)"
  cms_shell < "$REPO/scripts/tao_to_chuc_va_khoa_test.py"
  cms_shell < "$REPO/scripts/tao_khoa_test.py"
  { echo "DS_KHOA_CHON = ['course-v1:CUSC+TEST02+2026']"; cat "$REPO/scripts/cau_hinh_khoa.py"; } | cms_shell
fi

buoc "Nut 'Cap chung chi' o cuoi khoa DemoX (bo qua neu da co)"
cms_shell < "$REPO/scripts/them_nut_cap_chung_chi.py"

buoc "Chuong 'Bat dau: Xac thuc danh tinh' o dau khoa hoc"
cms_shell < "$REPO/scripts/them_chuong_bat_dau.py"

# -----------------------------------------------------------------------------
buoc "Trang chu chuyen sang Catalog"
lms_shell < "$REPO/scripts/trang_chu_catalog.py"
tutor dev restart lms
cho_lms
lms_shell <<'PY'
from django.core.cache import cache; cache.clear(); print('  da xoa cache')
PY

# -----------------------------------------------------------------------------
buoc "Giao dien MFE: chuyen trang xac minh cu + khung Xac thuc danh tinh (neu co ~/micro-frontend)"
SUA_MFE=""
if [ -f "$HOME/micro-frontend/frontend-app-account/src/index.jsx" ] && tutor mounts list | grep -q frontend-app-account; then
  python3 "$REPO/scripts/patch_mfe_account.py" || echo "  (bo qua patch MFE Account, xem HUONG_DAN_CAI_DAT_MAY_AO.md, Phan 9)"
fi
python3 "$REPO/cusc-idv/trien-khai/mfe/patch_mfe_idv.py" | tee /tmp/cusc_patch_mfe.txt
SUA_MFE="$(sed -n 's/^TIEP THEO: tutor dev restart //p' /tmp/cusc_patch_mfe.txt)"
if [ -n "$SUA_MFE" ]; then
  # shellcheck disable=SC2086
  tutor dev restart $SUA_MFE
  ok "Da khoi dong lai MFE: $SUA_MFE (doi ~90 giay de bien dich)"
fi

# -----------------------------------------------------------------------------
buoc "Kiem tra tong the"
lms_shell < "$REPO/scripts/kiem_tra.py"
for u in /api/cusc-idv/xac-thuc/ /; do
  echo "  http://$LMS$u -> $(curl -s --resolve "$LMS:127.0.0.1" -o /dev/null -w '%{http_code} %{redirect_url}' "http://$LMS$u")"
done

cat <<EOF

=====================================================================
 XONG. Con lai lam tay (xem HUONG_DAN_CAI_DAT_MAY_AO.md):
  1. Tao tai khoan Giao vu (Phan 4):  tutor dev do createuser giaovu1 giaovu1@example.com
                                      tutor dev exec lms ./manage.py lms cusc_idv_giaovu add giaovu1
  2. Bat camera tren trinh duyet cua may test (Phan 5: chrome://flags, Insecure origins treated as secure)
  3. Test toan bo luong (Phan 6)
 Sao luu file cu (neu co): $SAO_LUU
 Snapshot goi y: CUSC_IDV_ChungChi_OK
=====================================================================
EOF
