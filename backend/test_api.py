import os
import sys
sys.path.insert(0, r'C:\Users\ACER\Desktop\final project\backend')

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
import django
django.setup()

from rest_framework.test import APIClient
from apps.accounts.models import User

from apps.evidence.models import EvidenceFile
from apps.forensics.models import CNNPrediction

# Get user and evidence
user = User.objects.first()
images = EvidenceFile.objects.filter(file_category='IMAGE')
img = images.first()

print(f'Testing CNN inference API')
print(f'User: {user.username}')
print(f'Evidence: {img.evidence_id} - {img.original_filename}')

client = APIClient()
client.force_authenticate(user=user)

# Make POST request to /api/forensics/cnn/
url = '/api/forensics/cnn/'
data = {'evidence_id': img.id}
print(f'POST {url} with data: {data}')

response = client.post(url, data, format='json')
print(f'Status code: {response.status_code}')
print(f'Response: {response.data}')

# Check if CNNPrediction was created
preds = CNNPrediction.objects.filter(evidence=img)
print(f'\nCNN predictions for this evidence: {preds.count()}')
for p in preds:
    print(f'  - id={p.id}, label={p.prediction_label}, status={p.model_status}, version={p.model_version}, confidence={p.confidence_score}')