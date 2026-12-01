# Xem hoc vien dang o dau trong luong (ghi danh, diem, ho so CCCD, xac thuc, chung chi). Chay trong LMS:
#   { echo "TAI_KHOAN_CHON = 'hocvien03'"; cat ~/cusc-openedx/scripts/trang_thai.py; } | tutor dev exec -T lms ./manage.py lms shell
TAI_KHOAN = globals().get('TAI_KHOAN_CHON') or 'hocvien03'
KHOA = globals().get('KHOA_CHON') or 'course-v1:OpenedX+DemoX+DemoCourse'
from django.contrib.auth import get_user_model as G
from opaque_keys.edx.keys import CourseKey
from common.djangoapps.student.models import CourseEnrollment as E
from lms.djangoapps.grades.api import CourseGradeFactory as F
from lms.djangoapps.verify_student.services import IDVerificationService as V
from lms.djangoapps.certificates.models import GeneratedCertificate as C
from cusc_idv.models import IdentitySubmission as S
u = G().objects.get(username=TAI_KHOAN)
k = CourseKey.from_string(KHOA)
e = E.get_enrollment(u, k)
g = F().read(u, course_key=k)
c = C.certificate_for_student(u, k)
s = S.objects.filter(user=u).order_by('-pk').first()
print('TAI KHOAN:', TAI_KHOAN, '| KHOA:', KHOA)
print('GHI DANH:', e.mode if e else None, '| DIEM:', round((g.percent or 0) * 100), '% | DAT:', g.passed)
print('HO SO CCCD:', (s.ma_ho_so + ' ' + s.status) if s else None, '| XAC THUC:', V.user_is_verified(u))
print('CHUNG CHI:', c.status if c else None, ('http://local.openedx.io:8000/certificates/' + c.verify_uuid) if c and c.verify_uuid else '')
