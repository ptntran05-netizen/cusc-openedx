# Them chuong "Bat dau: Xac thuc danh tinh" len DAU khoa hoc (chay lai nhieu lan khong bi trung)
DS_KHOA = globals().get('DS_KHOA_CHON') or ['course-v1:CUSC+TEST02+2026', 'course-v1:OpenedX+DemoX+DemoCourse']
from django.contrib.auth import get_user_model
from opaque_keys.edx.keys import CourseKey
from xmodule.modulestore import ModuleStoreEnum
from xmodule.modulestore.django import modulestore

u = get_user_model().objects.get(username='admin')
store = modulestore()

KHUNG = """<div id="cusc-idv-start" style="border:1px solid #e5e7eb;border-radius:12px;padding:24px 20px;text-align:center;max-width:680px;margin:10px auto">
  <div id="cusc-idv-ic" style="font-size:42px;line-height:1">🪪</div>
  <h3 style="margin:10px 0 8px;color:#0b3d91">Xác thực danh tính (CCCD)</h3>
  <p id="cusc-idv-msg" style="color:#4b5563;margin:0 0 6px">Đang kiểm tra tình trạng xác thực của bạn…</p>
  <p id="cusc-idv-sub" style="color:#6b7280;font-size:14px;margin:0 0 14px"></p>
  <a id="cusc-idv-btn" href="http://local.openedx.io:8000/api/cusc-idv/xac-thuc/" target="_top"
     style="display:none;padding:12px 26px;background:#9D0054;color:#fff;border-radius:10px;font-weight:600;text-decoration:none">Xác thực ngay</a>
</div>
<script>
(function () {
  var ic = document.getElementById('cusc-idv-ic'), msg = document.getElementById('cusc-idv-msg');
  var sub = document.getElementById('cusc-idv-sub'), btn = document.getElementById('cusc-idv-btn');
  function show(icon, text, note, button) {
    ic.textContent = icon; msg.textContent = text; sub.textContent = note || '';
    if (button) { btn.textContent = button; btn.style.display = 'inline-block'; } else { btn.style.display = 'none'; }
  }
  fetch('/api/cusc-idv/v1/status/', { credentials: 'same-origin', headers: { Accept: 'application/json' } })
    .then(function (r) { if (!r.ok) { throw new Error(r.status); } return r.json(); })
    .then(function (d) {
      var s = d.submission, ma = s && s.ma_ho_so ? ' (mã hồ sơ ' + s.ma_ho_so + ')' : '';
      if (d.verified) {
        show('✅', 'Bạn đã xác thực danh tính' + ma + '.',
             'Không cần xác thực lại. Học xong, bấm Cấp chứng chỉ ở cuối khóa là nhận chứng chỉ ngay.', '');
      } else if (s && s.status === 'pending') {
        show('⏳', 'Hồ sơ xác thực' + ma + ' đang chờ duyệt.',
             'Bạn cứ học bình thường. Khi được duyệt, chứng chỉ sẽ được cấp ngay lúc bạn hoàn thành khóa học.', 'Xem hồ sơ');
      } else if (s && s.status === 'rejected') {
        show('❌', 'Hồ sơ xác thực' + ma + ' chưa được chấp nhận: ' + (s.reject_reason || 'thông tin chưa hợp lệ') + '.',
             'Vui lòng gửi lại hồ sơ để được cấp chứng chỉ khi hoàn thành khóa học.', 'Gửi lại hồ sơ');
      } else {
        show('🪪', 'Để nhận chứng chỉ khi hoàn thành khóa học, bạn cần xác thực danh tính bằng CCCD.',
             'Bạn có thể xác thực ngay bây giờ, trước khi học (khoảng 3 phút, chỉ 1 lần cho mọi khóa học). Cũng có thể học trước, xác thực sau.',
             'Xác thực ngay');
      }
    })
    .catch(function () {
      show('🪪', 'Bạn có thể xác thực danh tính bằng CCCD ngay bây giờ, trước khi học.',
           'Chỉ cần làm 1 lần cho mọi khóa học.', 'Xác thực ngay');
    });
})();
</script>"""

for KHOA in DS_KHOA:
    k = CourseKey.from_string(KHOA)
    if store.get_course(k) is None:
        print('BO QUA   |', KHOA, '| khong co khoa nay')
        continue
    with store.branch_setting(ModuleStoreEnum.Branch.draft_preferred, k):
        if store.has_item(k.make_usage_key('chapter', 'bat_dau')):
            print('DA CO    |', KHOA)
            continue
        course = store.get_course(k)
        ch = store.create_child(u.id, course.location, 'chapter', block_id='bat_dau',
                                fields={'display_name': 'Bắt đầu'})
        sq = store.create_child(u.id, ch.location, 'sequential', block_id='xac_thuc_truoc',
                                fields={'display_name': 'Xác thực danh tính'})
        vt = store.create_child(u.id, sq.location, 'vertical', block_id='xac_thuc_truoc_unit',
                                fields={'display_name': 'Xác thực danh tính'})
        store.create_child(u.id, vt.location, 'html', block_id='xac_thuc_truoc_html',
                           fields={'display_name': 'Xác thực danh tính', 'data': KHUNG, 'editor': 'raw'})
        # dua chuong moi len dau khoa hoc
        course = store.get_course(k)
        children = list(course.children)
        i = [c.block_id for c in children].index('bat_dau')
        children.insert(0, children.pop(i))
        course.children = children
        store.update_item(course, u.id)
        store.publish(ch.location, u.id)
        print('TAO MOI  |', KHOA, '| chuong "Bat dau" o vi tri dau tien')
