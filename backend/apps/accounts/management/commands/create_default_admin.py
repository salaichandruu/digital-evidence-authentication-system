import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.accounts.models import InvestigatorProfile

User = get_user_model()


class Command(BaseCommand):
    help = "Create default admin account if it does not exist."

    def handle(self, *args, **options):
        username = os.environ.get("DEFAULT_ADMIN_USERNAME", "admin")
        email = os.environ.get("DEFAULT_ADMIN_EMAIL", "admin@forensics.local")
        password = os.environ.get("DEFAULT_ADMIN_PASSWORD", "Admin@123456")

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f"User '{username}' already exists."))
            return

        admin_user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            first_name="System",
            last_name="Administrator",
            role=User.Role.ADMIN,
        )
        InvestigatorProfile.objects.get_or_create(
            user=admin_user,
            defaults={
                "badge_number": "ADM-0001",
                "department": "Digital Forensics Administration",
                "designation": "Chief Forensic Administrator",
                "specialization": "System Governance & Audit",
            },
        )
        self.stdout.write(
            self.style.SUCCESS(f"Created default admin user '{username}' (email: {email}).")
        )
