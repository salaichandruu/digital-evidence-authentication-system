from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        INVESTIGATOR = "INVESTIGATOR", "Investigator"

    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.INVESTIGATOR,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "users"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["role", "is_active"]),
        ]

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"


class InvestigatorProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="investigator_profile",
    )
    badge_number = models.CharField(max_length=50, unique=True)
    department = models.CharField(max_length=120, default="Cyber Crime Unit")
    designation = models.CharField(max_length=120, default="Digital Forensic Investigator")
    phone = models.CharField(max_length=30, blank=True, default="")
    specialization = models.CharField(max_length=150, blank=True, default="Digital Forensics")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "investigator_profiles"
        ordering = ["badge_number"]

    def __str__(self) -> str:
        return f"{self.user.get_full_name() or self.user.username} - {self.badge_number}"
