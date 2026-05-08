from decimal import Decimal

from .models import Domain, Response, RiskReport

ANSWER_VALUES = {
    Response.Answer.YES: Decimal("1.0"),
    Response.Answer.PARTIAL: Decimal("0.5"),
    Response.Answer.NO: Decimal("0.0"),
}


def risk_level_for_score(score):
    if score >= 85:
        return RiskReport.RiskLevel.LOW
    if score >= 70:
        return RiskReport.RiskLevel.MEDIUM
    if score >= 50:
        return RiskReport.RiskLevel.HIGH
    return RiskReport.RiskLevel.CRITICAL


def calculate_scores(assessment):
    responses = {
        response.question_id: response
        for response in assessment.responses.select_related("question", "question__domain")
    }
    domain_scores = {}
    weighted_total = Decimal("0")
    total_domain_weight = Decimal("0")

    domains = Domain.objects.prefetch_related("questions")

    for domain in domains:
        scored_total = Decimal("0")
        question_weight_total = Decimal("0")
        answered = 0

        for question in domain.questions.all():
            response = responses.get(question.id)
            if not response or response.answer == Response.Answer.NA:
                continue
            scored_total += ANSWER_VALUES[response.answer] * question.weight
            question_weight_total += question.weight
            answered += 1

        if question_weight_total:
            score = int(round((scored_total / question_weight_total) * 100))
            total_domain_weight += domain.weight
            weighted_total += Decimal(score) * domain.weight
        else:
            score = 0

        domain_scores[domain.name] = {
            "score": score,
            "weight": float(domain.weight),
            "answered_questions": answered,
        }

    overall_score = int(round(weighted_total / total_domain_weight)) if total_domain_weight else 0
    return overall_score, domain_scores


def recommendations_for(assessment, overall_score, domain_scores):
    recommendations = []
    weak_domains = [
        name for name, data in domain_scores.items() if int(data.get("score", 0)) < 70
    ]

    if overall_score < 50:
        recommendations.append(
            "Treat cyber risk as a material deal issue. Require executive-level remediation commitments before close."
        )
    elif overall_score < 70:
        recommendations.append(
            "Prioritize remediation in the transition services agreement and reserve budget for post-close controls uplift."
        )
    elif overall_score < 85:
        recommendations.append(
            "Proceed with targeted remediation milestones for medium-risk domains during integration planning."
        )
    else:
        recommendations.append(
            "Maintain diligence evidence and validate control continuity during integration."
        )

    for domain in weak_domains:
        recommendations.append(f"Improve {domain} controls and request evidence before final risk acceptance.")

    industry = assessment.company.industry
    if industry == assessment.company.Industry.HEALTHCARE_PHARMA:
        recommendations.append(
            "Validate HIPAA safeguards and FDA 21 CFR Part 11 controls for regulated data, audit trails, and electronic records."
        )
    elif industry == assessment.company.Industry.FINANCIAL:
        recommendations.append(
            "Map control gaps to GLBA, FFIEC, PCI DSS, and SOC 2 commitments where applicable."
        )
    elif industry == assessment.company.Industry.RETAIL:
        recommendations.append(
            "Confirm PCI DSS scope, payment processor responsibilities, and breach notification readiness."
        )

    return "\n".join(f"- {item}" for item in recommendations)


def generate_or_update_report(assessment):
    overall_score, domain_scores = calculate_scores(assessment)
    risk_level = risk_level_for_score(overall_score)
    recommendations = recommendations_for(assessment, overall_score, domain_scores)
    report, _ = RiskReport.objects.update_or_create(
        assessment=assessment,
        defaults={
            "overall_score": overall_score,
            "risk_level": risk_level,
            "domain_scores": domain_scores,
            "recommendations": recommendations,
        },
    )
    return report
