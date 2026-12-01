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
