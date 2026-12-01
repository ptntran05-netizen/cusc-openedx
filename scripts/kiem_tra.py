import re
from datetime import timedelta
from importlib.metadata import version
from django.conf import settings as s
from django.contrib.sites.shortcuts import get_current_site
from django.db.migrations.recorder import MigrationRecorder
from django.test import RequestFactory
from django.utils.timezone import now
from lms.djangoapps.verify_student.models import ManualVerification as M
from openedx.core.djangoapps.content.course_overviews.models import CourseOverview as O
from openedx.core.djangoapps.signals.signals import COURSE_CERT_AWARDED as A
from openedx.core.djangoapps.site_configuration.models import SiteConfiguration as SC
from xmodule.modulestore.django import modulestore
from cusc_idv.models import IdentitySubmission as S
print('1 PHIEN BAN      :', version('cusc-idv'))
print('2 MIGRATION      :', sorted(MigrationRecorder.Migration.objects.filter(app='cusc_idv').values_list('name', flat=True)))
print('3 THONG SO       : hieu luc', s.CUSC_IDV_VALID_DAYS, 'ngay | anh luu', s.CUSC_IDV_STORE_MAX_SIDE, 'px | upload toi da', s.CUSC_IDV_MAX_UPLOAD_MB, 'MB')
q = M.objects.filter(status='approved', reason__startswith='CUSC IDV')
print('4 XAC MINH       :', q.count(), 'nguoi da duyet |', q.filter(expiration_date__lt=now() + timedelta(days=3650)).count(), 'nguoi CHUA gia han 100 nam')
names = [n for sub in S.objects.all() for n in (sub.id_front.name, sub.id_back.name, sub.portrait.name) if n]
print('5 TEN ANH        :', len(names), 'anh |', sum(1 for n in names if not re.search(r'/HS-\d{6}_', n)), 'anh CHUA dung ten ma ho so')
print('6 EMAIL CHUC MUNG:', 'da noi' if any('cusc_idv_congrats_email' in str(r[0]) for r in A.receivers) else 'CHUA NOI', '| may chu email:', getattr(s, 'EMAIL_HOST', ''))
ms = modulestore()
for o in O.objects.all():
    print('7 KHOA', o.id, '| chuong Bat dau:', ms.has_item(o.id.make_usage_key('chapter', 'bat_dau')),
          '| nut Cap CC:', any('cusc-idv/chung-chi' in (b.data or '') for b in ms.get_items(o.id, qualifiers={'category': 'html'})))
site = get_current_site(RequestFactory().get('/', HTTP_HOST=s.LMS_BASE))
c = SC.objects.filter(site=site).first()
print('8 TRANG CHU      :', 'Catalog' if c and c.enabled and c.site_values.get('ENABLE_CATALOG_MICROFRONTEND') else 'CHUA chuyen Catalog')
