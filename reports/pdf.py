from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def build_risk_report_pdf(report):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )
    styles = getSampleStyleSheet()
    story = []

    assessment = report.assessment
    company = assessment.company

    story.append(Paragraph("CyberDueDiligence Risk Report", styles["Title"]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph(f"Target: {company.name}", styles["Heading2"]))
    story.append(Paragraph(f"Industry: {company.get_industry_display()}", styles["Normal"]))
    story.append(Paragraph(f"Assessor: {assessment.assessor.get_username()}", styles["Normal"]))
    story.append(Spacer(1, 0.2 * inch))

    summary_data = [
        ["Overall Score", "Risk Level", "Generated"],
        [f"{report.overall_score}/100", report.get_risk_level_display(), report.generated_at.strftime("%Y-%m-%d %H:%M")],
    ]
    summary = Table(summary_data, colWidths=[1.7 * inch, 1.7 * inch, 2.2 * inch])
    summary.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f2742")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.append(summary)
    story.append(Spacer(1, 0.25 * inch))

    story.append(Paragraph("Domain Scores", styles["Heading2"]))
    domain_rows = [["Domain", "Score", "Weight", "Answered Questions"]]
    for domain, data in report.domain_scores.items():
        domain_rows.append(
            [
                domain,
                f"{data.get('score', 0)}",
                f"{data.get('weight', 1)}",
                f"{data.get('answered_questions', 0)}",
            ]
        )
    domain_table = Table(domain_rows, colWidths=[2.7 * inch, 1 * inch, 1 * inch, 1.5 * inch])
    domain_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e2e8f0")),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(domain_table)
    story.append(Spacer(1, 0.25 * inch))

    story.append(Paragraph("Recommendations", styles["Heading2"]))
    for line in report.recommendations.splitlines():
        if line.strip():
            story.append(Paragraph(line, styles["BodyText"]))
            story.append(Spacer(1, 0.07 * inch))

    if company.industry == company.Industry.HEALTHCARE_PHARMA:
        story.append(Spacer(1, 0.12 * inch))
        story.append(Paragraph("Industry Compliance Flags", styles["Heading2"]))
        story.append(Paragraph("HIPAA safeguards review required.", styles["BodyText"]))
        story.append(Paragraph("FDA 21 CFR Part 11 electronic records and signatures review required.", styles["BodyText"]))

    doc.build(story)
    buffer.seek(0)
    return buffer
