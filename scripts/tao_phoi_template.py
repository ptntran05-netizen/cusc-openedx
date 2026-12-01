# Tao mau phoi CUSC 2026 (phoi mac dinh) + 2 template chung chi honor/verified (ban co trang xac minh).
# Chay trong LMS (repo duoc mount vao /mnt/cusc-openedx):
#   tutor dev exec -T lms ./manage.py lms shell < ~/cusc-openedx/scripts/tao_phoi_template.py
# Chay lai nhieu lan khong sao: phoi da co anh thi giu nguyen, template thi cap nhat noi dung moi nhat.
REPO = '/mnt/cusc-openedx'
from django.core.files import File
from lms.djangoapps.certificates.models import CertificateTemplate
from cusc_cert import edx, services
from cusc_cert.admin import _slug_trong, _vi_tri_khoi_dau
from cusc_cert.models import MauPhoi

mau, moi = MauPhoi.objects.get_or_create(ma='cusc-2026', defaults={'ten': 'Phôi CUSC 2026', 'la_mac_dinh': True})
if not mau.la_mac_dinh:
    mau.la_mac_dinh = True
    mau.save()
if mau.phien_ban_hien_tai_id:
    print('PHOI     | DA CO cusc-2026, phien ban', mau.phien_ban_hien_tai.so, '| anh', mau.phien_ban_hien_tai.anh_slug)
else:
    Asset = edx.certificate_asset_model()
    slug = _slug_trong('cusc-phoi-cusc-2026')
    anh = Asset(description='CUSC phoi cusc-2026', asset_slug=slug)
    with open(REPO + '/phoi/cusc_phoi_2026_en.jpg', 'rb') as f:
        anh.asset = File(f, name='cusc_phoi_2026_en.jpg')
        anh.save()          # CertificateTemplateAsset.save() tu luu 2 lan, khong dung objects.create()
    pb = services.tao_phien_ban(mau, slug, _vi_tri_khoi_dau(mau), nguoi='cai_dat', ghi_chu='Anh phoi: %s' % slug)
    print('PHOI     | TAO MOI cusc-2026, phien ban', pb.so, '| anh', slug, '|', anh.asset.url)

html = open(REPO + '/phoi/cusc_phoi_chung_plugin.html', encoding='utf-8').read()
assert 'xm-nut' in html and 'ma_so' in html, 'template khong phai ban moi'
for mode in ('honor', 'verified'):
    t, moi = CertificateTemplate.objects.update_or_create(
        name='CUSC Phoi chung - %s' % mode,
        defaults={'description': 'Phoi CUSC 2026, moi khoa', 'template': html, 'organization_id': None,
                  'course_key': None, 'mode': mode, 'is_active': True, 'language': None})
    print('TEMPLATE |', 'TAO MOI' if moi else 'CAP NHAT', t.name, '| trang xac minh:', 'xm-nut' in t.template)
cu = CertificateTemplate.objects.filter(is_active=True).exclude(name__startswith='CUSC Phoi chung - ')
for t in cu:
    print('TEMPLATE | TAT (bo tick Is active, khong xoa):', t.id, t.name)
cu.update(is_active=False)
