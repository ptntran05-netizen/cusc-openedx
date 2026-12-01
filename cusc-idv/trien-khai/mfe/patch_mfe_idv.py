"""Gan khung "Xac thuc danh tinh" vao trang Ho so (Profile MFE) va Tai khoan (Account MFE).

Chay tren may ao:  python3 ~/cusc-openedx/cusc-idv/trien-khai/mfe/patch_mfe_idv.py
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
