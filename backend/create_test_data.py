import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.investigations.models import Investigation
from apps.accounts.models import User

user = User.objects.get(username='admin')
inv = Investigation.objects.create(
    title='Test Case', 
    description='Test description', 
    cybercrime_category='IMAGE_FORGERY', 
    incident_date='2024-01-01',
    lead_investigator=user, 
    created_by=user
)
print('Created investigation:', inv.case_id)