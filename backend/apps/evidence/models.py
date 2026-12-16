import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.investigations.models import Investigation


def generate_evidence_id() -> str:
    year = timezone.now().year
    short = uuid.uuid4().hex[:8].upper()
    return f"EVD-{year}-{short}"


class EvidenceFile(models.Model):
    class FileCategory(models.TextChoices):
        IMAGE = "IMAGE", "Image"
        VIDEO = "VIDEO", "Video"
        AUDIO = "AUDIO", "Audio"
        DOCUMENT = "DOCUMENT", "Document"
        DATA = "DATA", "Tabular / Text Data"

    class IntegrityStatus(models.TextChoices):
        PENDING = "PENDING", "Pending Verification"
        VERIFIED = "INTEGRITY_VERIFIED", "Integrity Verified"
        MISMATCH = "INTEGRITY_MISMATCH", "Integrity Mismatch"

    evidence_id = models.CharField(
        max_length=36,
        unique=True,
        default=generate_evidence_id,
        db_index=True,
    )
    investigation = models.ForeignKey(
        Investigation,
        on_delete=models.CASCADE,
        related_name="evidence_files",
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="uploaded_evidence",
    )
    original_filename = models.CharField(max_length=255)
    file_extension = models.CharField(max_length=16, db_index=True)
    file_category = models.CharField(
        max_length=20,
        choices=FileCategory.choices,
        db_index=True,
    )
    mime_type = models.CharField(max_length=120)
    file_size = models.BigIntegerField()
    encrypted_file_path = models.CharField(max_length=500)
    is_encrypted = models.BooleanField(default=True)
    integrity_status = models.CharField(
        max_length=24,
        choices=IntegrityStatus.choices,
        default=IntegrityStatus.VERIFIED,
        db_index=True,
    )
    description = models.TextField(blank=True, default="")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "evidence_files"
        ordering = ["-uploaded_at"]
        indexes = [
            models.Index(fields=["investigation", "file_category"]),
            models.Index(fields=["integrity_status"]),
        ]

    def __str__(self) -> str:
        return f"{self.evidence_id} ({self.original_filename})"


class EvidenceHash(models.Model):
    class VerificationStatus(models.TextChoices):
        VERIFIED = "INTEGRITY_VERIFIED", "Integrity Verified"
        MISMATCH = "INTEGRITY_MISMATCH", "Integrity Mismatch"

    evidence = models.OneToOneField(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="hash_record",
    )
    algorithm = models.CharField(max_length=20, default="SHA-256")
    original_hash = models.CharField(max_length=64, db_index=True)
    latest_verified_hash = models.CharField(max_length=64, blank=True, default="")
    verification_status = models.CharField(
        max_length=24,
        choices=VerificationStatus.choices,
        default=VerificationStatus.VERIFIED,
    )
    last_verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_hashes",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "evidence_hashes"

    def __str__(self) -> str:
        return f"{self.evidence.evidence_id} SHA-256: {self.original_hash[:12]}..."


class EncryptionRecord(models.Model):
    evidence = models.OneToOneField(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="encryption_record",
    )
    algorithm = models.CharField(max_length=32, default="AES-256-GCM")
    nonce_b64 = models.CharField(max_length=64)
    key_version = models.CharField(max_length=32, default="v1")
    encrypted_at = models.DateTimeField(auto_now_add=True)
    last_decrypted_at = models.DateTimeField(null=True, blank=True)
    last_decrypted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="decryption_events",
    )
    decryption_count = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "encryption_records"

    def __str__(self) -> str:
        return f"{self.evidence.evidence_id} ({self.algorithm})"
