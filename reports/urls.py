from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("<int:report_id>/", views.report_detail, name="detail"),
    path("<int:report_id>/pdf/", views.report_pdf, name="pdf"),
    path("compare/", views.compare, name="compare"),
]
