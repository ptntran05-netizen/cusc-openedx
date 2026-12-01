"""Ai duoc duyet ho so CCCD: Quan tri he thong (superuser) va nhom Giao vu."""
from django.conf import settings


def reviewer_group_name():
    return getattr(settings, "CUSC_IDV_REVIEWER_GROUP", "Giáo vụ")


def is_reviewer(user):
    if not (user and user.is_authenticated and user.is_active):
        return False
    return user.is_superuser or user.groups.filter(name=reviewer_group_name()).exists()
