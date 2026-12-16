import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken
from apps.accounts.models import User
from apps.investigations.models import Investigation

# Get a user and create a JWT token
user = User.objects.get(username='admin')
token = AccessToken.for_user(user)
client = APIClient()
client.credentials(HTTP_AUTHORIZATION=f'Bearer {str(token)}')

# Test investigations list
print("Testing /api/investigations/...")
response = client.get('/api/investigations/')
print(f"Status: {response.status_code}")
print(f"Data: {response.data}")

# Test evidence list
print("\nTesting /api/evidence/...")
response = client.get('/api/evidence/')
print(f"Status: {response.status_code}")
print(f"Data count: {len(response.data) if isinstance(response.data, list) else response.data.get('count', 0)}")

# Test dashboard
print("\nTesting /api/dashboard/investigator/...")
response = client.get('/api/dashboard/investigator/')
print(f"Status: {response.status_code}")
if response.status_code == 200:
    import json
    data = response.data
    print(f"Total investigations: {data.get('stats', {}).get('total_investigations', 'N/A')}")
    print(f"Total evidence: {data.get('stats', {}).get('total_evidence', 'N/A')}")
    print(f"CNN model status: {data.get('cnn_model', {}).get('status', 'N/A')}")