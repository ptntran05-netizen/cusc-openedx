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
