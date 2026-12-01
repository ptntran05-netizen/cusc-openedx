#!/usr/bin/env bash
# Cai lai cusc-idv vao container LMS sau khi container bi tao lai
# (tutor images build openedx-dev, tutor dev launch, tutor mounts add/remove, nang cap Tutor...).
# `tutor dev restart lms` thi KHONG can chay. Chay lai nhieu lan khong sao. Khong xoa gi.
set -euo pipefail
if tutor dev exec -T lms pip show cusc-idv >/dev/null 2>&1; then
  echo "[OK] cusc-idv van con trong container LMS, khong can cai lai"
else
  tutor dev exec -T lms pip install -e /mnt/cusc-openedx/cusc-idv
  tutor dev restart lms
  echo "[OK] Da cai lai cusc-idv va khoi dong lai LMS"
fi
tutor dev exec -T lms python -c "import cusc_idv.qr as q; print('zxing-cpp OK' if q._zxing() else 'THIEU zxing-cpp')"
