from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import CompanyForm, StartAssessmentForm
from .models import Assessment, Company, Domain, Question, Response
from .scoring import generate_or_update_report


def landing(request):
    return render(request, "landing.html")


def methodology(request):
    return render(request, "assessments/methodology.html")


@login_required
def dashboard(request):
    companies = Company.objects.filter(created_by=request.user).prefetch_related(
        Prefetch(
            "assessments",
            queryset=Assessment.objects.select_related("risk_report").order_by("-created_at"),
        )
    )
    assessments = (
        Assessment.objects.filter(assessor=request.user)
        .select_related("company")
        .prefetch_related("responses")
        .order_by("-created_at")[:10]
    )
    return render(
        request,
        "assessments/dashboard.html",
        {"companies": companies, "assessments": assessments},
    )


@login_required
def add_company(request):
    if request.method == "POST":
        form = CompanyForm(request.POST)
        if form.is_valid():
            company = form.save(commit=False)
            company.created_by = request.user
            company.save()
            messages.success(request, "Company added.")
            return redirect("assessments:dashboard")
    else:
        form = CompanyForm()
    return render(request, "assessments/company_form.html", {"form": form})


@login_required
def start_assessment(request):
    if request.method == "POST":
        form = StartAssessmentForm(request.POST, user=request.user)
        if form.is_valid():
            assessment = Assessment.objects.create(
                company=form.cleaned_data["company"],
                assessor=request.user,
            )
            messages.success(request, "Assessment created. Start with the first domain.")
            return redirect("assessments:wizard", assessment_id=assessment.id)
    else:
        form = StartAssessmentForm(user=request.user)
    return render(request, "assessments/start_assessment.html", {"form": form})


def _user_assessment_or_404(user, assessment_id):
    return get_object_or_404(
        Assessment.objects.select_related("company", "assessor"),
        id=assessment_id,
        assessor=user,
        company__created_by=user,
    )


@login_required
def assessment_wizard(request, assessment_id, domain_id=None):
    assessment = _user_assessment_or_404(request.user, assessment_id)
    domains = list(Domain.objects.prefetch_related("questions"))
    if not domains:
        messages.warning(request, "Seed the question bank before running assessments.")
        return redirect("assessments:dashboard")

    current_domain = (
        get_object_or_404(Domain.objects.prefetch_related("questions"), id=domain_id)
        if domain_id
        else domains[0]
    )
    domain_ids = [domain.id for domain in domains]
    current_index = domain_ids.index(current_domain.id)
    questions = list(current_domain.questions.all())
    existing = {
        response.question_id: response
        for response in Response.objects.filter(
            assessment=assessment,
            question__domain=current_domain,
        )
    }
    question_rows = [(question, existing.get(question.id)) for question in questions]

    if request.method == "POST":
        for question in questions:
            answer = request.POST.get(f"answer_{question.id}")
            notes = request.POST.get(f"notes_{question.id}", "").strip()
            if answer in Response.Answer.values:
                Response.objects.update_or_create(
                    assessment=assessment,
                    question=question,
                    defaults={"answer": answer, "notes": notes},
                )

        if assessment.status == Assessment.Status.DRAFT:
            assessment.status = Assessment.Status.IN_PROGRESS
            assessment.save(update_fields=["status"])

        if "complete" in request.POST:
            return redirect("assessments:complete", assessment_id=assessment.id)

        if current_index + 1 < len(domains):
            next_domain = domains[current_index + 1]
            return redirect(
                "assessments:wizard_domain",
                assessment_id=assessment.id,
                domain_id=next_domain.id,
            )
        return redirect("assessments:complete", assessment_id=assessment.id)

    previous_domain = domains[current_index - 1] if current_index > 0 else None
    next_domain = domains[current_index + 1] if current_index + 1 < len(domains) else None
    progress = int(((current_index + 1) / len(domains)) * 100)

    return render(
        request,
        "assessments/wizard.html",
        {
            "assessment": assessment,
            "domains": domains,
            "current_domain": current_domain,
            "question_rows": question_rows,
            "answer_choices": Response.Answer.choices,
            "previous_domain": previous_domain,
            "next_domain": next_domain,
            "progress": progress,
            "current_index": current_index + 1,
            "total_domains": len(domains),
        },
    )


@login_required
def complete_assessment(request, assessment_id):
    assessment = _user_assessment_or_404(request.user, assessment_id)
    if not assessment.completed_at:
        assessment.completed_at = timezone.now()
    assessment.status = Assessment.Status.COMPLETE
    assessment.save(update_fields=["status", "completed_at"])
    report = generate_or_update_report(assessment)
    messages.success(request, "Risk report generated.")
    return redirect("reports:detail", report_id=report.id)
