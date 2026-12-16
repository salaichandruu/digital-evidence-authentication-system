import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone


def generate_case_id() -> str:
    year = timezone.now().year
    short = uuid.uuid4().hex[:6].upper()
    return f"CASE-{year}-{short}"


class Investigation(models.Model):
    class Category(models.TextChoices):
        IMAGE_FORGERY = "IMAGE_FORGERY", "Digital Image Forgery"
        VIDEO_MANIPULATION = "VIDEO_MANIPULATION", "Video Manipulation / Deepfake"
        IDENTITY_THEFT = "IDENTITY_THEFT", "Identity Theft & Impersonation"
        FINANCIAL_FRAUD = "FINANCIAL_FRAUD", "Cyber Financial Fraud"
        DOCUMENT_TAMPERING = "DOCUMENT_TAMPERING", "Document Forgery / Tampering"
        DATA_BREACH = "DATA_BREACH", "Unauthorized Access / Data Breach"
        CYBER_HARASSMENT = "CYBER_HARASSMENT", "Cyber Harassment / Extortion"
        OTHER = "OTHER", "Other Cybercrime"

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
        CLOSED = "CLOSED", "Closed"
        ARCHIVED = "ARCHIVED", "Archived"

    case_id = models.CharField(
        max_length=32,
        unique=True,
        default=generate_case_id,
        db_index=True,
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    cybercrime_category = models.CharField(
        max_length=40,
        choices=Category.choices,
        default=Category.IMAGE_FORGERY,
        db_index=True,
    )
    incident_date = models.DateField()
    suspect_info = models.TextField(blank=True, default="")
    victim_info = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )
    lead_investigator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assigned_investigations",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_investigations",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "investigations"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "cybercrime_category"]),
            models.Index(fields=["lead_investigator", "status"]),
        ]

    def __str__(self) -> str:
        return f"{self.case_id}: {self.title}"
