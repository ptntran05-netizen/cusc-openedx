# Trang chu LMS chuyen sang Catalog MFE: ghi ENABLE_CATALOG_MICROFRONTEND vao Site configuration cua site LMS
# (plugin homepage dat False; Site configuration duoc uu tien hon). Chay trong LMS:
#   tutor dev exec -T lms ./manage.py lms shell < ~/cusc-openedx/scripts/trang_chu_catalog.py
from django.conf import settings
from django.contrib.sites.shortcuts import get_current_site
from django.core.cache import cache
from django.test import RequestFactory
from openedx.core.djangoapps.site_configuration.models import SiteConfiguration as SC

site = get_current_site(RequestFactory().get('/', HTTP_HOST=settings.LMS_BASE))
cfg, moi = SC.objects.get_or_create(site=site, defaults={'enabled': True, 'site_values': {}})
v = dict(cfg.site_values or {})
v['ENABLE_CATALOG_MICROFRONTEND'] = True
cfg.site_values = v
cfg.enabled = True
cfg.save()
cache.clear()
print('TRANG CHU| site', site.id, site.domain, '| tao moi' if moi else '| cap nhat', '| catalog:', settings.CATALOG_MICROFRONTEND_URL)
