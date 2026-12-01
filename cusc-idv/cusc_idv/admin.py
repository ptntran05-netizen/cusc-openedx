"""Ho so CCCD KHONG con nam trong LMS Administration.

- An khoi menu LMS Admin.
- Moi duong dan cu /admin/cusc_idv/identitysubmission/... tu chuyen sang trang duyet rieng
  /api/cusc-idv/duyet/ (chi Quan tri he thong va Giao vu vao duoc).
"""
from django.contrib import admin
from django.shortcuts import redirect

from .models import IdentitySubmission


def _to_detail(object_id):
    try:
        return redirect("cusc_idv:review_detail", pk=int(object_id))
    except (TypeError, ValueError):
        return redirect("cusc_idv:review_list")


@admin.register(IdentitySubmission)
class IdentitySubmissionAdmin(admin.ModelAdmin):
    def has_module_permission(self, request):
        return False   # khong hien trong menu LMS Admin

    def changelist_view(self, request, extra_context=None):
        return redirect("cusc_idv:review_list")

    def add_view(self, request, form_url="", extra_context=None):
        return redirect("cusc_idv:review_list")

    def change_view(self, request, object_id, form_url="", extra_context=None):
        return _to_detail(object_id)

    def history_view(self, request, object_id, extra_context=None):
        return _to_detail(object_id)

    def delete_view(self, request, object_id, extra_context=None):
        return _to_detail(object_id)
