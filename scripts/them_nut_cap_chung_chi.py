# Them chuong "Hoan thanh > Nhan chung chi" (nut "Cap chung chi") vao CUOI khoa hoc.
# Chay trong Studio (CMS):
#   tutor dev exec -T cms ./manage.py cms shell < ~/cusc-openedx/scripts/them_nut_cap_chung_chi.py
# Khoa khac: { echo "DS_KHOA_CHON = ['course-v1:TOCHUC+MA+DOT']"; cat ~/cusc-openedx/scripts/them_nut_cap_chung_chi.py; } | tutor dev exec -T cms ./manage.py cms shell
# Khoa da co nut (bat ky unit nao chua link /api/cusc-idv/chung-chi/) thi bo qua. Chay lai nhieu lan khong bi trung.
# May chu that co ten mien khac thi doi LMS_URL.
DS_KHOA = globals().get('DS_KHOA_CHON') or ['course-v1:OpenedX+DemoX+DemoCourse']
LMS_URL = 'http://local.openedx.io:8000'
USERNAME = 'admin'

from django.contrib.auth import get_user_model
from opaque_keys.edx.keys import CourseKey
from xmodule.modulestore import ModuleStoreEnum
from xmodule.modulestore.django import modulestore


def nut(khoa):
    return ('<div style="text-align:center;margin:28px 0">\n'
            '  <p style="margin:0 0 14px;color:#374151">Hoàn thành khóa học? Bấm nút bên dưới để nhận chứng chỉ.\n'
            '  Nếu chưa xác thực danh tính, hệ thống sẽ hướng dẫn bạn xác thực bằng CCCD.</p>\n'
            '  <a href="' + LMS_URL + '/api/cusc-idv/chung-chi/?khoa=' + khoa + '"\n'
            '     target="_top"\n'
            '     style="display:inline-block;padding:13px 30px;background:#9D0054;color:#fff;border-radius:10px;'
            'font-weight:600;font-size:16px;text-decoration:none">\n'
            '    🎓 Cấp chứng chỉ\n'
            '  </a>\n'
            '</div>')


u = get_user_model().objects.get(username=USERNAME)
store = modulestore()
for KHOA in DS_KHOA:
    k = CourseKey.from_string(KHOA)
    if store.get_course(k) is None:
        print('BO QUA   |', KHOA, '| khong co khoa nay')
        continue
    with store.branch_setting(ModuleStoreEnum.Branch.draft_preferred, k):
        co_san = [b for b in store.get_items(k, qualifiers={'category': 'html'}) if 'cusc-idv/chung-chi' in (b.data or '')]
        if co_san:
            print('DA CO NUT|', KHOA, '|', co_san[0].location)
            continue
        course = store.get_course(k)
        ch = store.create_child(u.id, course.location, 'chapter', block_id='hoan_thanh',
                                fields={'display_name': 'Hoàn thành'})
        sq = store.create_child(u.id, ch.location, 'sequential', block_id='nhan_chung_chi',
                                fields={'display_name': 'Nhận chứng chỉ'})
        vt = store.create_child(u.id, sq.location, 'vertical', block_id='nhan_chung_chi_unit',
                                fields={'display_name': 'Nhận chứng chỉ'})
        store.create_child(u.id, vt.location, 'html', block_id='nut_cap_chung_chi',
                           fields={'display_name': 'Nhận chứng chỉ', 'data': nut(KHOA), 'editor': 'raw'})
        store.publish(ch.location, u.id)
        print('TAO MOI  |', KHOA, '| chuong "Hoan thanh > Nhan chung chi" o cuoi khoa, da Publish')
