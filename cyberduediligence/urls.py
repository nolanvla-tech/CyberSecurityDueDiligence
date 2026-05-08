from django.contrib import admin
from django.urls import include, path

from assessments.views import landing, methodology

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", landing, name="landing"),
    path("methodology/", methodology, name="methodology"),
    path("accounts/", include("accounts.urls")),
    path("assessments/", include("assessments.urls")),
    path("reports/", include("reports.urls")),
]
