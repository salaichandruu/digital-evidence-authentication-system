import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.accounts.models import InvestigatorProfile

User = get_user_model()


class Command(BaseCommand):
    help = "Create a default investigator account if it does not exist."

    def handle(self, *args, **options):
        username = os.environ.get("DEFAULT_INVESTIGATOR_USERNAME", "investigator")
        email = os.environ.get("DEFAULT_INVESTIGATOR_EMAIL", "investigator@forensics.local")
        password = os.environ.get("DEFAULT_INVESTIGATOR_PASSWORD", "Investigator@123456")

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f"User '{username}' already exists."))
            return

        investigator_user = User.objects.create(
            username=username,
            email=email,
            role=User.Role.INVESTIGATOR,
            is_active=True,
            is_staff=False,
            is_superuser=False,
            first_name="Forensic",
            last_name="Investigator",
        )
        investigator_user.set_password(password)
        investigator_user.save()

        InvestigatorProfile.objects.get_or_create(
            user=investigator_user,
            defaults={
                "badge_number": f"INV-{investigator_user.id:04d}",
                "department": "Cyber Crime Unit",
                "designation": "Digital Forensic Investigator",
                "phone": "",
                "specialization": "Digital Forensics",
            },
        )
        self.stdout.write(
            self.style.SUCCESS(f"Created default investigator user '{username}' (email: {email}).")
        )