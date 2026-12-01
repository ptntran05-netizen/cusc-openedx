from django.urls import path

from . import views

app_name = "cusc_cert"

urlpatterns = [
    path("v1/phoi/<slug:ma>/vi-tri/", views.luu_vi_tri, name="luu_vi_tri"),
]
