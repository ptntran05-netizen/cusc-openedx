"""MFE Tai khoan: /account/id-verification -> trang xac thuc CCCD cua CUSC.

Chay tren may ao:  python3 ~/cusc-openedx/scripts/patch_mfe_account.py
- Sao luu src/index.jsx -> src/index.jsx.bak-cusc-idv (chi lan dau).
- Chep CuscIdvRedirect.jsx vao src/cusc-idv/, doi component cua route /id-verification.
- Chay lai nhieu lan khong sao.
"""
import os
import re
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
APP = Path.home() / "micro-frontend" / "frontend-app-account"
p = APP / "src" / "index.jsx"
if not p.is_file():
    raise SystemExit(f"BO QUA | khong co {p}")
(APP / "src" / "cusc-idv").mkdir(parents=True, exist_ok=True)
shutil.copyfile(REPO / "cusc-idv" / "trien-khai" / "mfe" / "CuscIdvRedirect.jsx",
                APP / "src" / "cusc-idv" / "CuscIdvRedirect.jsx")
bak = p.with_name("index.jsx.bak-cusc-idv")
if not bak.exists():
    shutil.copyfile(p, bak)
s = p.read_text(encoding="utf-8")
if "<CuscIdvRedirect" in s:
    print("DA CO | index.jsx da dung CuscIdvRedirect, khong sua gi them")
    raise SystemExit
m = re.search(r'(path="/?id-verification(?:/\*)?"\s*element=\{)<([A-Za-z0-9_]+)\s*/>(\})', s)
if not m:
    raise SystemExit("LOI  | khong tim thay route id-verification trong index.jsx (khong sua gi)")
old = m.group(2)
s = s[:m.start()] + m.group(1) + "<CuscIdvRedirect />" + m.group(3) + s[m.end():]
# Component cu khong con dung -> bo dong import cua no (tranh loi eslint no-unused-vars)
t = re.sub(r'^import\s+%s\s+from\s+[\'"][^\'"]+[\'"];?[ \t]*\n' % old, '', s, count=1, flags=re.M)
if not re.search(r'\b%s\b' % old, t):
    s = t
s = "import CuscIdvRedirect from './cusc-idv/CuscIdvRedirect';\n" + s
p.write_text(s, encoding="utf-8")
print("OK   | /id-verification -> CuscIdvRedirect (thay cho %s), sao luu %s" % (old, bak.name))
