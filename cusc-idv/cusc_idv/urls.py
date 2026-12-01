from django.urls import path

from . import views, views_cert, views_review

app_name = "cusc_idv"

urlpatterns = [
    # Hoc vien
    path("xac-thuc/", views.verify_page, name="verify_page"),
    path("v1/status/", views.StatusView.as_view(), name="status"),
    path("v1/scan-qr/", views.ScanQrView.as_view(), name="scan_qr"),
    path("v1/submit/", views.SubmitView.as_view(), name="submit"),
    path("chung-chi/", views_cert.certificate_request, name="certificate_request"),
    # Nguoi duyet (Quan tri he thong, Giao vu)
    path("duyet/", views_review.review_list, name="review_list"),
    path("duyet/<int:pk>/", views_review.review_detail, name="review_detail"),
    path("v1/image/<int:pk>/<str:field>/", views.image_view, name="image"),
]
