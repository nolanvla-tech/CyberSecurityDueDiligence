from django.urls import path

from . import views

app_name = "assessments"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("companies/add/", views.add_company, name="add_company"),
    path("start/", views.start_assessment, name="start_assessment"),
    path("<int:assessment_id>/wizard/", views.assessment_wizard, name="wizard"),
    path(
        "<int:assessment_id>/wizard/<int:domain_id>/",
        views.assessment_wizard,
        name="wizard_domain",
    ),
    path("<int:assessment_id>/complete/", views.complete_assessment, name="complete"),
]
