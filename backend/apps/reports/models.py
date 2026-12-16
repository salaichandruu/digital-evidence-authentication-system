import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.investigations.models import Investigation
from apps.evidence.models import EvidenceFile


def generate_report_id() -> str:
    year = timezone.now().year
    short = uuid.uuid4().hex[:6].upper()
    return f"RPT-{year}-{short}"


class ForensicReport(models.Model):
    report_id = models.CharField(
        max_length=32,
        unique=True,
        default=generate_report_id,
        db_index=True,
    )
    investigation = models.ForeignKey(
        Investigation,
        on_delete=models.CASCADE,
        related_name="reports",
    )
    evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports",
    )
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="generated_reports",
    )
    title = models.CharField(max_length=255)
    investigator_conclusions = models.TextField(blank=True, default="")
    automated_findings_summary = models.JSONField(default=dict)
    pdf_file_path = models.CharField(max_length=500)
    generated_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "forensic_reports"
        ordering = ["-generated_at"]

    def __str__(self) -> str:
        return f"{self.report_id} - {self.title}"
