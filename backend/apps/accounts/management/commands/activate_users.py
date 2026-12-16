import os
from django.core.management.base import BaseCommand
from apps.accounts.models import User


class Command(BaseCommand):
    help = "Activate all inactive users in the database."

    def handle(self, *args, **options):
        inactive_users = User.objects.filter(is_active=False)
        count = inactive_users.count()
        inactive_users.update(is_active=True)
        # Also ensure is_staff is set for admins
        admin_users = inactive_users.filter(role=User.Role.ADMIN)
        admin_users.update(is_staff=True)
        self.stdout.write(
            self.style.SUCCESS(f"Activated {count} inactive users, including {admin_users.count()} admins.")
        )