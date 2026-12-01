# TEST NHANH: cho tai khoan TEST dat khoa ma khong can hoc (ghi diem 100%, tu ghi danh honor).
# CHI DUNG CHO TAI KHOAN TEST. Chay trong LMS:
#   { echo "DS_TAI_KHOAN_CHON = ['hocvien03']"; cat ~/cusc-openedx/scripts/test_nhanh.py; } | tutor dev exec -T lms ./manage.py lms shell
# Khoa khac: them dong  KHOA_CHON = 'course-v1:TOCHUC+MA+DOT'
DS_TAI_KHOAN = globals().get('DS_TAI_KHOAN_CHON') or ['hocvien03']
KHOA = globals().get('KHOA_CHON') or 'course-v1:OpenedX+DemoX+DemoCourse'
from django.contrib.auth import get_user_model
from opaque_keys.edx.keys import CourseKey
from common.djangoapps.student.models import CourseEnrollment
from lms.djangoapps.grades.models import PersistentCourseGrade
from lms.djangoapps.grades.api import CourseGradeFactory
k = CourseKey.from_string(KHOA)
for ten in DS_TAI_KHOAN:
    u = get_user_model().objects.get(username=ten)
    e = CourseEnrollment.get_enrollment(u, k)
    if not e or not e.is_active or e.mode == 'audit':
        CourseEnrollment.enroll(u, k, mode='honor')
    PersistentCourseGrade.update_or_create(u.id, k, percent_grade=1.0, letter_grade='Pass', passed=True,
                                           grading_policy_hash='cusc-test-nhanh')
    g = CourseGradeFactory().read(u, course_key=k)
    e = CourseEnrollment.get_enrollment(u, k)
    print('TEST NHANH', ten, '|', KHOA, '| ghi danh:', e.mode, '| diem:', round(g.percent * 100), '% | dat:', g.passed)
