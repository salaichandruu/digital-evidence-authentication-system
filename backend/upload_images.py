import os
import django
from django.db import models

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.evidence.models import EvidenceFile, generate_evidence_id
from apps.investigations.models import Investigation
from apps.accounts.models import User
from django.conf import settings
from pathlib import Path
from PIL import Image
import io

project_dir = r'C:\Users\ACER\Desktop\final project'

# Get an investigation
investigation = Investigation.objects.first()
print(f"Using investigation: {investigation.case_id} - {investigation.title}")

# Get a user to assign as uploader
user = User.objects.first()
print(f"Using user: {user.id} - {user.username}")

# Load authentic and tampered images from the dataset
dataset_dir = Path(project_dir) / 'ai_models' / 'dataset'

# Load a couple of images for uploading
authentic_img_path = dataset_dir / 'authentic' / 'au_0000.jpg'
tampered_img_path = dataset_dir / 'tampered' / 'tp_0000.jpg'

# Read image bytes
with open(authentic_img_path, 'rb') as f:
    authentic_bytes = f.read()
    
with open(tampered_img_path, 'rb') as f:
    tampered_bytes = f.read()

print(f"Authentic image size: {len(authentic_bytes)} bytes")
print(f"Tampered image size: {len(tampered_bytes)} bytes")

# Create EvidenceFile records for both images
# First, get the encrypted file path format used by the system
evidence_id_1 = generate_evidence_id()
evidence_id_2 = generate_evidence_id()

# Create the first evidence record (authentic image)
ev1 = EvidenceFile(
    evidence_id=evidence_id_1,
    investigation=investigation,
    uploaded_by=user,
    original_filename=authentic_img_path.name,
    file_extension=authentic_img_path.suffix.lower(),
    file_category='IMAGE',
    mime_type='image/jpeg',
    file_size=len(authentic_bytes),
    encrypted_file_path=f'ai_models/dataset/authentic/{authentic_img_path.name}',
    is_encrypted=False,  # For test images, mark as not encrypted
    integrity_status='INTEGRITY_VERIFIED',
    description='Authentic image for CNN training - used as evidence'
)

# Save the evidence file to database
ev1.save()

# Create the second evidence record (tampered image)
ev2 = EvidenceFile(
    evidence_id=evidence_id_2,
    investigation=investigation,
    uploaded_by=user,
    original_filename=tampered_img_path.name,
    file_extension=tampered_img_path.suffix.lower(),
    file_category='IMAGE',
    mime_type='image/jpeg',
    file_size=len(tampered_bytes),
    encrypted_file_path=f'ai_models/dataset/tampered/{tampered_img_path.name}',
    is_encrypted=False,
    integrity_status='INTEGRITY_VERIFIED',
    description='Tampered image for CNN training - used as evidence'
)

ev2.save()

print(f"\nCreated evidence record 1: {ev1.evidence_id} - {ev1.original_filename}")
print(f"  Category: {ev1.file_category}, Size: {ev1.file_size}")
print(f"  Investigation: {ev1.investigation.case_id}")

print(f"\nCreated evidence record 2: {ev2.evidence_id} - {ev2.original_filename}")
print(f"  Category: {ev2.file_category}, Size: {ev2.file_size}")
print(f"  Investigation: {ev2.investigation.case_id}")

# Verify IMAGE evidence now exists
image_evidence = EvidenceFile.objects.filter(file_category='IMAGE')
print(f"\nTotal IMAGE evidence records: {image_evidence.count()}")
for ev in image_evidence:
    print(f"  - {ev.evidence_id}: {ev.original_filename} ({ev.file_category})")