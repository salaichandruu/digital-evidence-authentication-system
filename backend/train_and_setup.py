import os
import django
import sys

# Setup Django
sys.path.insert(0, r'C:\Users\ACER\Desktop\final\project\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.evidence.models import EvidenceFile
from apps.investigations.models import Investigation

# 1. Check for IMAGE evidence
image_evidence = EvidenceFile.objects.filter(file_category='IMAGE')
print(f"\nIMAGE evidence count: {image_evidence.count()}")
for ev in image_evidence:
    print(f"  - {ev.evidence_id}: {ev.original_filename}")

# 2. List all evidence categories
all_cats = EvidenceFile.objects.values_list('file_category', flat=True).distinct()
print(f"\nAll evidence categories: {list(all_cats)}")

# 3. Check investigations
investigations = Investigation.objects.all()
print(f"\nInvestigations count: {investigations.count()}")
for inv in investigations:
    print(f"  - case_id: {inv.case_id}, title: {inv.title}")

# 4. Check model weights
from django.conf import settings
from pathlib import Path
model_path = Path(settings.CNN_MODEL_PATH)
print(f"\nModel path: {model_path}")
print(f"Model exists: {model_path.exists()}")
meta_path = model_path.parent / "model_metadata.json"
if meta_path.exists():
    print(f"Meta content: {meta_path.read_text()}")