from django.contrib import admin

from .models import Assessment, Company, Domain, Question, Response, RiskReport


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "industry", "employee_count", "created_by", "created_at")
    list_filter = ("industry", "created_at")
    search_fields = ("name", "hq_location", "website")


@admin.register(Domain)
class DomainAdmin(admin.ModelAdmin):
    list_display = ("name", "weight")
    search_fields = ("name",)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("framework_reference", "domain", "weight")
    list_filter = ("domain",)
    search_fields = ("text", "framework_reference")


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("company", "assessor", "status", "created_at", "completed_at")
    list_filter = ("status", "created_at")
    search_fields = ("company__name", "assessor__username")


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ("assessment", "question", "answer")
    list_filter = ("answer", "question__domain")


@admin.register(RiskReport)
class RiskReportAdmin(admin.ModelAdmin):
    list_display = ("assessment", "overall_score", "risk_level", "generated_at")
    list_filter = ("risk_level",)
