import hashlib
import json
from django.conf import settings
from django.db import models
from apps.evidence.models import EvidenceFile
from apps.investigations.models import Investigation


class ChainOfCustody(models.Model):
    class Action(models.TextChoices):
        EVIDENCE_UPLOADED = "EVIDENCE_UPLOADED", "Evidence Uploaded"
        EVIDENCE_ACCESSED = "EVIDENCE_ACCESSED", "Evidence Accessed"
        EVIDENCE_DECRYPTED = "EVIDENCE_DECRYPTED", "Evidence Decrypted for Analysis"
        EVIDENCE_ANALYSED = "EVIDENCE_ANALYSED", "Evidence Analysed"
        HASH_VERIFIED = "HASH_VERIFIED", "SHA-256 Hash Verified"
        INTEGRITY_MISMATCH = "INTEGRITY_MISMATCH", "Integrity Mismatch Detected"
        EVIDENCE_DOWNLOADED = "EVIDENCE_DOWNLOADED", "Evidence Downloaded"
        REPORT_GENERATED = "REPORT_GENERATED", "Forensic Report Generated"

    evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="custody_records",
    )
    investigation = models.ForeignKey(
        Investigation,
        on_delete=models.CASCADE,
        related_name="custody_records",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="custody_actions",
    )
    action = models.CharField(max_length=40, choices=Action.choices, db_index=True)
    details = models.TextField(blank=True, default="")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    previous_record_hash = models.CharField(max_length=64, blank=True, default="")
    record_hash = models.CharField(max_length=64, blank=True, default="")
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "chain_of_custody"
        ordering = ["-timestamp", "-id"]
        indexes = [
            models.Index(fields=["evidence", "timestamp"]),
            models.Index(fields=["investigation", "timestamp"]),
        ]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValueError("ChainOfCustody records are append-only and cannot be modified.")
        last = ChainOfCustody.objects.filter(evidence=self.evidence).order_by("-id").first()
        self.previous_record_hash = last.record_hash if last else "GENESIS"
        super().save(*args, **kwargs)
        payload = json.dumps(
            {
                "id": self.id,
                "evidence_id": self.evidence_id,
                "actor_id": self.actor_id,
                "action": self.action,
                "details": self.details,
                "previous_record_hash": self.previous_record_hash,
                "timestamp": self.timestamp.isoformat(),
            },
            sort_keys=True,
        )
        computed = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        ChainOfCustody.objects.filter(pk=self.pk).update(record_hash=computed)
        self.record_hash = computed

    def delete(self, *args, **kwargs):
        raise ValueError("ChainOfCustody records are append-only and cannot be deleted.")


class Notification(models.Model):
    class Severity(models.TextChoices):
        INFO = "INFO", "Info"
        WARNING = "WARNING", "Warning"
        CRITICAL = "CRITICAL", "Critical"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    severity = models.CharField(
        max_length=16,
        choices=Severity.choices,
        default=Severity.INFO,
        db_index=True,
    )
    is_read = models.BooleanField(default=False, db_index=True)
    related_evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )
    related_investigation = models.ForeignKey(
        Investigation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]


class AuditLog(models.Model):
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=100, db_index=True)
    resource_type = models.CharField(max_length=64, db_index=True)
    resource_id = models.CharField(max_length=64, blank=True, default="")
    details = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "audit_logs"
        ordering = ["-timestamp", "-id"]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValueError("AuditLog records are append-only and cannot be modified.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("AuditLog records are append-only and cannot be deleted.")
