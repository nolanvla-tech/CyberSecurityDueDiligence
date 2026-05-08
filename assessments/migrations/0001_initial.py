# Generated for CyberDueDiligence.
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Domain",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120, unique=True)),
                ("description", models.TextField()),
                ("weight", models.DecimalField(decimal_places=2, default=1.0, max_digits=5)),
            ],
            options={"ordering": ["id"]},
        ),
        migrations.CreateModel(
            name="Company",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=255)),
                ("industry", models.CharField(choices=[("healthcare_pharma", "Healthcare/Pharma"), ("financial", "Financial"), ("tech", "Tech"), ("retail", "Retail"), ("other", "Other")], max_length=32)),
                ("employee_count", models.PositiveIntegerField()),
                ("annual_revenue", models.DecimalField(decimal_places=2, max_digits=14)),
                ("hq_location", models.CharField(max_length=255)),
                ("website", models.URLField(blank=True)),
                ("notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="companies", to=settings.AUTH_USER_MODEL)),
            ],
            options={"verbose_name_plural": "companies", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Question",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.TextField()),
                ("framework_reference", models.CharField(max_length=100)),
                ("weight", models.DecimalField(decimal_places=2, default=1.0, max_digits=5)),
                ("domain", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="questions", to="assessments.domain")),
            ],
            options={"ordering": ["domain_id", "id"]},
        ),
        migrations.CreateModel(
            name="Assessment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(choices=[("draft", "Draft"), ("in_progress", "In Progress"), ("complete", "Complete")], default="draft", max_length=20)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("completed_at", models.DateTimeField(blank=True, null=True)),
                ("assessor", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="assessments", to=settings.AUTH_USER_MODEL)),
                ("company", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="assessments", to="assessments.company")),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="Response",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("answer", models.CharField(choices=[("yes", "Yes"), ("partial", "Partial"), ("no", "No"), ("na", "N/A")], max_length=12)),
                ("notes", models.TextField(blank=True)),
                ("assessment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="responses", to="assessments.assessment")),
                ("question", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="responses", to="assessments.question")),
            ],
            options={"ordering": ["question__domain_id", "question_id"], "unique_together": {("assessment", "question")}},
        ),
        migrations.CreateModel(
            name="RiskReport",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("overall_score", models.PositiveSmallIntegerField()),
                ("risk_level", models.CharField(choices=[("critical", "Critical"), ("high", "High"), ("medium", "Medium"), ("low", "Low")], max_length=20)),
                ("domain_scores", models.JSONField(default=dict)),
                ("recommendations", models.TextField()),
                ("generated_at", models.DateTimeField(auto_now=True)),
                ("assessment", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="risk_report", to="assessments.assessment")),
            ],
            options={"ordering": ["-generated_at"]},
        ),
    ]
