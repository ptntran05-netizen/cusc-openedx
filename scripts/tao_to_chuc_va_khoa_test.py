# Tao to chuc CUSC va khoa rong course-v1:CUSC+TEST02+2026 (Lap Trinh Can Ban). Chay trong CMS:
#   tutor dev exec -T cms ./manage.py cms shell < ~/cusc-openedx/scripts/tao_to_chuc_va_khoa_test.py
USERNAME = 'admin'
from django.contrib.auth import get_user_model
from django.core.management import call_command
from opaque_keys.edx.keys import CourseKey
from organizations.models import Organization
from xmodule.modulestore.django import modulestore

o, moi = Organization.objects.get_or_create(short_name='CUSC', defaults={'name': 'Cantho University Software Center', 'active': True})
print('TO CHUC  | CUSC |', 'TAO MOI' if moi else 'DA CO')
k = CourseKey.from_string('course-v1:CUSC+TEST02+2026')
if modulestore().get_course(k) is not None:
    print('KHOA     | DA CO', k)
else:
    u = get_user_model().objects.get(username=USERNAME)
    call_command('create_course', 'split', str(u.id), 'CUSC', 'TEST02', '2026', 'Lập Trình Căn Bản', '2026-11-13')
    print('KHOA     | TAO MOI', k)
