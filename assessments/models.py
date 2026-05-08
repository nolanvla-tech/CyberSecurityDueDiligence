from django.conf import settings
from django.db import models
from django.utils import timezone


class Company(models.Model):
    class Industry(models.TextChoices):
        HEALTHCARE_PHARMA = "healthcare_pharma", "Healthcare/Pharma"
        FINANCIAL = "financial", "Financial"
        TECH = "tech", "Tech"
        RETAIL = "retail", "Retail"
        OTHER = "other", "Other"

    name = models.CharField(max_length=255)
    industry = models.CharField(max_length=32, choices=Industry.choices)
    employee_count = models.PositiveIntegerField()
    annual_revenue = models.DecimalField(max_digits=14, decimal_places=2)
    hq_location = models.CharField(max_length=255)
    website = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="companies",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "companies"

    def __str__(self):
        return self.name


class Domain(models.Model):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField()
    weight = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class Question(models.Model):
    domain = models.ForeignKey(Domain, on_delete=models.CASCADE, related_name="questions")
    text = models.TextField()
    framework_reference = models.CharField(max_length=100)
    weight = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)

    class Meta:
        ordering = ["domain_id", "id"]

    def __str__(self):
        return f"{self.framework_reference}: {self.text[:80]}"


class Assessment(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETE = "complete", "Complete"

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="assessments")
    assessor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assessments",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.company.name} assessment #{self.pk}"

    def mark_complete(self):
        self.status = self.Status.COMPLETE
        self.completed_at = timezone.now()
        self.save(update_fields=["status", "completed_at"])


class Response(models.Model):
    class Answer(models.TextChoices):
        YES = "yes", "Yes"
        PARTIAL = "partial", "Partial"
        NO = "no", "No"
        NA = "na", "N/A"

    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.CASCADE,
        related_name="responses",
    )
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="responses")
    answer = models.CharField(max_length=12, choices=Answer.choices)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ("assessment", "question")
        ordering = ["question__domain_id", "question_id"]

    def __str__(self):
        return f"{self.assessment_id} - {self.question_id}: {self.get_answer_display()}"


class RiskReport(models.Model):
    class RiskLevel(models.TextChoices):
        CRITICAL = "critical", "Critical"
        HIGH = "high", "High"
        MEDIUM = "medium", "Medium"
        LOW = "low", "Low"

    assessment = models.OneToOneField(
        Assessment,
        on_delete=models.CASCADE,
        related_name="risk_report",
    )
    overall_score = models.PositiveSmallIntegerField()
    risk_level = models.CharField(max_length=20, choices=RiskLevel.choices)
    domain_scores = models.JSONField(default=dict)
    recommendations = models.TextField()
    generated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-generated_at"]

    def __str__(self):
        return f"{self.assessment} - {self.get_risk_level_display()}"
