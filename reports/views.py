import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render

from assessments.models import Assessment, Company, RiskReport

from .pdf import build_risk_report_pdf


def _user_report_or_404(user, report_id):
    return get_object_or_404(
        RiskReport.objects.select_related("assessment", "assessment__company"),
        id=report_id,
        assessment__assessor=user,
        assessment__company__created_by=user,
    )


@login_required
def report_detail(request, report_id):
    report = _user_report_or_404(request.user, report_id)
    domain_labels = list(report.domain_scores.keys())
    domain_values = [data.get("score", 0) for data in report.domain_scores.values()]
    compliance_flags = []

    if report.assessment.company.industry == Company.Industry.HEALTHCARE_PHARMA:
        compliance_flags = [
            "HIPAA Privacy and Security Rule diligence required",
            "FDA 21 CFR Part 11 controls for electronic records and signatures required",
        ]

    return render(
        request,
        "reports/risk_report.html",
        {
            "report": report,
            "domain_labels": json.dumps(domain_labels),
            "domain_values": json.dumps(domain_values),
            "compliance_flags": compliance_flags,
        },
    )


@login_required
def report_pdf(request, report_id):
    report = _user_report_or_404(request.user, report_id)
    pdf_buffer = build_risk_report_pdf(report)
    filename = f"{report.assessment.company.name.replace(' ', '_')}_cyber_risk_report.pdf"
    return FileResponse(pdf_buffer, as_attachment=True, filename=filename)


@login_required
def compare(request):
    completed_assessments = (
        Assessment.objects.filter(
            assessor=request.user,
            company__created_by=request.user,
            risk_report__isnull=False,
        )
        .select_related("company", "risk_report")
        .order_by("-created_at")
    )
    selected = []

    if request.method == "POST":
        ids = request.POST.getlist("assessments")
        if len(ids) < 2 or len(ids) > 3:
            messages.error(request, "Choose 2 or 3 completed assessments to compare.")
            return redirect("reports:compare")

        selected = list(
            completed_assessments.filter(id__in=ids).select_related("risk_report")
        )
        if len(selected) != len(ids):
            messages.error(request, "One or more selected assessments could not be found.")
            return redirect("reports:compare")

        domain_names = []
        for assessment in selected:
            for domain in assessment.risk_report.domain_scores.keys():
                if domain not in domain_names:
                    domain_names.append(domain)

        chart_datasets = [
            {
                "label": assessment.company.name,
                "data": [
                    assessment.risk_report.domain_scores.get(domain, {}).get("score", 0)
                    for domain in domain_names
                ],
            }
            for assessment in selected
        ]
        comparison_rows = [
            {
                "assessment": assessment,
                "scores": [
                    assessment.risk_report.domain_scores.get(domain, {}).get("score", 0)
                    for domain in domain_names
                ],
            }
            for assessment in selected
        ]

        return render(
            request,
            "reports/compare_results.html",
            {
                "selected": selected,
                "comparison_rows": comparison_rows,
                "domain_names": domain_names,
                "domain_labels": json.dumps(domain_names),
                "chart_datasets": json.dumps(chart_datasets),
            },
        )

    return render(
        request,
        "reports/compare_select.html",
        {"assessments": completed_assessments},
    )
