# Cau hinh chung chi cho khoa hoc: che do honor, chung chi kich hoat (1 nguoi ky), Overrides don vi / thoi luong.
# Chay trong Studio (CMS):
#   tutor dev exec -T cms ./manage.py cms shell < ~/cusc-openedx/scripts/cau_hinh_khoa.py
# Khoa khac: { echo "DS_KHOA_CHON = ['course-v1:TOCHUC+MA+DOT']"; cat ~/cusc-openedx/scripts/cau_hinh_khoa.py; } | tutor dev exec -T cms ./manage.py cms shell
# Da co cau hinh thi giu nguyen (chi bo sung phan con thieu). Tai khoan admin ten khac thi doi USERNAME.
DS_KHOA = globals().get('DS_KHOA_CHON') or ['course-v1:OpenedX+DemoX+DemoCourse']
USERNAME = 'admin'
NGUOI_KY = {'name': 'Lê Hoàng Thảo', 'title': 'Director', 'organization': 'CUSC'}
OVERRIDES = {'cusc_don_vi': 'Cantho University Software Center', 'cusc_thoi_luong': '40 Training Hours'}

from django.contrib.auth import get_user_model
from opaque_keys.edx.keys import CourseKey
from common.djangoapps.course_modes.models import CourseMode
from openedx.core.djangoapps.content.course_overviews.models import CourseOverview
from xmodule.modulestore import ModuleStoreEnum
from xmodule.modulestore.django import modulestore

u = get_user_model().objects.get(username=USERNAME)
store = modulestore()
for KHOA in DS_KHOA:
    k = CourseKey.from_string(KHOA)
    if store.get_course(k) is None:
        print('BO QUA   |', KHOA, '| khong co khoa nay')
        continue
    with store.branch_setting(ModuleStoreEnum.Branch.draft_preferred, k):
        course = store.get_course(k)
        certs = list((course.certificates or {}).get('certificates', []))
        if not certs:
            certs = [{'id': 1, 'name': 'Chung chi CUSC', 'description': 'Chung chi khoa hoc', 'is_active': True,
                      'version': 1, 'course_title': '',
                      'signatories': [dict(NGUOI_KY, id=1, signature_image_path='')]}]
            ghi = 'TAO MOI chung chi'
        else:
            certs[0]['is_active'] = True
            if not certs[0].get('signatories'):
                certs[0]['signatories'] = [dict(NGUOI_KY, id=1, signature_image_path='')]
            ghi = 'DA CO %s chung chi (kich hoat cai dau)' % len(certs)
        course.certificates = {'certificates': certs}
        ov = dict(course.cert_html_view_overrides or {})
        for key, val in OVERRIDES.items():
            ov.setdefault(key, val)
        course.cert_html_view_overrides = ov
        store.update_item(course, u.id)
    m, moi = CourseMode.objects.get_or_create(course=CourseOverview.get_from_id(k), mode_slug='honor',
                                              defaults={'mode_display_name': 'Honor', 'min_price': 0, 'currency': 'usd'})
    print('KHOA     |', KHOA, '|', ghi, '| honor:', 'TAO MOI' if moi else 'DA CO', '| overrides:', ov)
    if len(certs) > 1:
        print('CANH BAO |', KHOA, '| co', len(certs), 'khoi Certificate details: vao Studio xoa bot, chi giu 1')
