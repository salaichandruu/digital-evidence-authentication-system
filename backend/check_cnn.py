import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.conf import settings
from pathlib import Path
from apps.evidence.models import EvidenceFile

# Check model weights
model_path = Path(settings.CNN_MODEL_PATH)
print(f"Model path: {model_path}")
print(f"Model exists: {model_path.exists()}")

# Check IMAGE evidence
image_evidence = EvidenceFile.objects.filter(file_category='IMAGE')
print(f"\nIMAGE evidence count: {image_evidence.count()}")
for ev in image_evidence:
    print(f"  - {ev.evidence_id}: {ev.original_filename}")

# Check cnn_predictions
from apps.forensics.models import CNNPrediction
cnn_preds = CNNPrediction.objects.all()
print(f"\nCNN predictions count: {cnn_preds.count()}")
for pred in cnn_preds:
    print(f"  - id={pred.id}: label={pred.prediction_label}, status={pred.model_status}")