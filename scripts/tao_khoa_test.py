KHOA = 'course-v1:CUSC+TEST02+2026'
from datetime import datetime, timezone as tz
from django.contrib.auth import get_user_model
from django.core.management import call_command
from opaque_keys.edx.keys import CourseKey
from xmodule.modulestore import ModuleStoreEnum
from xmodule.modulestore.django import modulestore

u = get_user_model().objects.get(username='admin')
k = CourseKey.from_string(KHOA)
store = modulestore()

CAU_HOI = """<problem>
<multiplechoiceresponse>
<label>1 + 1 = ?</label>
<choicegroup type="MultipleChoice">
<choice correct="false">1</choice>
<choice correct="true">2</choice>
<choice correct="false">3</choice>
</choicegroup>
</multiplechoiceresponse>
</problem>"""

NUT = """<div style="text-align:center;margin:28px 0">
  <p style="margin:0 0 14px;color:#374151">Hoàn thành khóa học? Bấm nút bên dưới để nhận chứng chỉ.
  Nếu chưa xác thực danh tính, hệ thống sẽ hướng dẫn bạn xác thực bằng CCCD.</p>
  <a href="http://local.openedx.io:8000/api/cusc-idv/chung-chi/?khoa=""" + KHOA + """"
     target="_top"
     style="display:inline-block;padding:13px 30px;background:#9D0054;color:#fff;border-radius:10px;font-weight:600;font-size:16px;text-decoration:none">
    🎓 Cấp chứng chỉ
  </a>
</div>"""


def con(parent, kind, bid, **fields):
    """Tao khoi con (chay lai nhieu lan khong bi trung)."""
    loc = k.make_usage_key(kind, bid)
    if store.has_item(loc):
        print('DA CO    |', kind, bid)
        return store.get_item(loc)
    print('TAO MOI  |', kind, bid)
    return store.create_child(u.id, parent.location, kind, block_id=bid, fields=fields)


with store.branch_setting(ModuleStoreEnum.Branch.draft_preferred, k):
    course = store.get_course(k)
    course.self_paced = True                                   # tu hoc: dat la xem chung chi ngay
    course.start = datetime(2026, 11, 13, tzinfo=tz.utc)
    course.enrollment_start = datetime(2026, 11, 13, tzinfo=tz.utc)
    course.grading_policy = {                                  # 1 bai Homework = 100%, dat >= 50%
        'GRADER': [{'type': 'Homework', 'min_count': 1, 'drop_count': 0, 'short_label': 'HW', 'weight': 1.0}],
        'GRADE_CUTOFFS': {'Pass': 0.5},
    }
    course.cert_html_view_overrides = {'cusc_don_vi': 'Cantho University Software Center',
                                       'cusc_thoi_luong': '10 Training Hours'}
    course.certificates = {'certificates': [{                  # chung chi da kich hoat, 1 nguoi ky
        'id': 1, 'name': 'Chung chi CUSC', 'description': 'Chung chi khoa hoc', 'is_active': True,
        'version': 1, 'course_title': '',
        'signatories': [{'id': 1, 'name': 'Lê Hoàng Thảo', 'title': 'Director', 'organization': 'CUSC',
                         'signature_image_path': ''}],
    }]}
    store.update_item(course, u.id)
    course = store.get_course(k)

    ch = con(course, 'chapter', 'chuong_1', display_name='Chương 1')
    sq = con(ch, 'sequential', 'bai_kiem_tra', display_name='Bài kiểm tra', graded=True, format='Homework')
    vt = con(sq, 'vertical', 'cau_hoi_1', display_name='Câu hỏi 1')
    con(vt, 'problem', 'cau_hoi_1_pb', display_name='Câu hỏi 1', data=CAU_HOI, max_attempts=3)

    ch2 = con(course, 'chapter', 'hoan_thanh', display_name='Hoàn thành')
    sq2 = con(ch2, 'sequential', 'nhan_chung_chi', display_name='Nhận chứng chỉ')
    vt2 = con(sq2, 'vertical', 'nhan_chung_chi_unit', display_name='Nhận chứng chỉ')
    con(vt2, 'html', 'nut_cap_chung_chi', display_name='Nhận chứng chỉ', data=NUT, editor='raw')

    store.publish(course.location, u.id)
print('DA PUBLISH', KHOA)
call_command('reindex_course', KHOA)
print('DA DUA VAO TIM KIEM (Catalog)')
