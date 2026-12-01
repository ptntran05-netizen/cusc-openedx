"""Trang duyet ho so CCCD rieng (tach khoi LMS Administration).

Chi Quan tri he thong (superuser) va thanh vien nhom "Giao vu" moi vao duoc.
"""
import re
from functools import wraps

from django.contrib import messages
from django.contrib.messages import get_messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from . import services
from .models import IdentitySubmission
from .permissions import is_reviewer
from .rules import age_on, check_age, check_cccd_binding
from .ui import site_context
from .utils import vn_date, vn_datetime

S = IdentitySubmission
TABS = [
    (S.STATUS_PENDING, "Chờ duyệt"),
    (S.STATUS_APPROVED, "Đã duyệt"),
    (S.STATUS_REJECTED, "Từ chối"),
    ("all", "Tất cả"),
]


def reviewer_required(view):
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not is_reviewer(request.user):
            return HttpResponseForbidden(
                "Bạn không có quyền duyệt hồ sơ CCCD. Chỉ Quản trị hệ thống và Giáo vụ được truy cập.")
        return view(request, *args, **kwargs)
    return wrapper


def _row(sub):
    return {
        "obj": sub,
        "masked": sub.masked_id(),
        "created": vn_datetime(sub.created_at),
        "reviewed": vn_datetime(sub.reviewed_at) or "",
        "reviewer": sub.reviewed_by.username if sub.reviewed_by else "",
    }


@reviewer_required
def review_list(request):
    tab = request.GET.get("tt", S.STATUS_PENDING)
    q = (request.GET.get("q") or "").strip()

    qs = S.objects.select_related("user", "reviewed_by").order_by("-created_at")
    if tab != "all":
        qs = qs.filter(status=tab)
    if q:
        # Ma ho so: "HS-000016", "HS000016", "hs16" ; ma tai khoan: "u000092"
        m_hs = re.fullmatch(r"(?i)hs-?0*(\d+)", q.replace(" ", ""))
        m_u = re.fullmatch(r"(?i)u0*(\d+)(_.*)?", q.replace(" ", ""))
        tat_ca = S.objects.select_related("user", "reviewed_by").order_by("-created_at")   # tim theo ma: moi trang thai
        if m_hs:
            qs = tat_ca.filter(pk=int(m_hs.group(1)))
        elif m_u:
            qs = tat_ca.filter(user_id=int(m_u.group(1)))
        else:
            qs = qs.filter(Q(user__username__icontains=q) | Q(user__email__icontains=q)
                           | Q(full_name__icontains=q) | Q(id_number__icontains=q)
                           | Q(phone_number__icontains=q)
                           | Q(phone_number__icontains="".join(ch for ch in q if ch.isdigit()).lstrip("0") or q))

    counts = dict(S.objects.values_list("status").annotate(n=Count("id")))
    tabs = [{"key": k, "label": label,
             "count": sum(counts.values()) if k == "all" else counts.get(k, 0),
             "active": k == tab} for k, label in TABS]

    page = Paginator(qs, 20).get_page(request.GET.get("trang"))
    return render(request, "cusc_idv/review_list.html", {
        **site_context(request), "reviewer_name": request.user.username, "messages": get_messages(request),
        "tabs": tabs, "tab": tab, "q": q, "page": page,
        "rows": [_row(s) for s in page.object_list],
    })


@reviewer_required
@require_http_methods(["GET", "POST"])
def review_detail(request, pk):
    sub = get_object_or_404(S.objects.select_related("user", "reviewed_by"), pk=pk)

    if request.method == "POST":
        action = request.POST.get("action")
        if sub.status != S.STATUS_PENDING:
            messages.warning(request, "Hồ sơ này đã được xử lý trước đó.")
        elif action == "approve":
            try:
                services.approve(sub, request.user)
                messages.success(request, f"Đã DUYỆT hồ sơ #{sub.pk} của {sub.user.username}.")
            except services.CccdBindingError as exc:
                messages.error(request, f"Không thể duyệt: {exc}")
        elif action == "reject":
            reason = (request.POST.get("reason") or "").strip()
            if not reason:
                messages.error(request, "Vui lòng nhập lý do từ chối.")
            else:
                services.reject(sub, request.user, reason)
                messages.warning(request, f"Đã TỪ CHỐI hồ sơ #{sub.pk}. Lý do: {reason}")
        return redirect("cusc_idv:review_detail", pk=sub.pk)

    warning = None
    if sub.status == S.STATUS_PENDING:
        warning = check_cccd_binding(sub.user, sub.id_number) or check_age(sub.date_of_birth)

    history = [_row(s) for s in S.objects.filter(user=sub.user).exclude(pk=sub.pk).order_by("-created_at")]
    return render(request, "cusc_idv/review_detail.html", {
        **site_context(request), "reviewer_name": request.user.username, "messages": get_messages(request),
        "sub": sub,
        "row": _row(sub),
        "dob": vn_date(sub.date_of_birth),
        "age": age_on(sub.date_of_birth),
        "warning": warning,
        "history": history,
        "images": [("id_front", "CCCD mặt trước"), ("id_back", "CCCD mặt sau"), ("portrait", "Ảnh chân dung")],
    })
