import os
import sys

# Add backend directory to path
sys.path.insert(0, r'C:\Users\ACER\Desktop\final project\backend')

import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.forensics.cnn_service import run_cnn_inference
from apps.evidence.models import EvidenceFile

# Get an image evidence
images = EvidenceFile.objects.filter(file_category='IMAGE')
print('IMAGE evidence count:', images.count())
for img in images:
    print('  ', img.evidence_id, img.original_filename)

# Read the first image
if images.exists():
    img = images.first()
    # Use the actual file path
    actual_path = r'C:\Users\ACER\Desktop\final project\ai_models\dataset\authentic\au_0000.jpg'
    if os.path.exists(actual_path):
        with open(actual_path, 'rb') as f:
            image_bytes = f.read()
        print(f'Read {len(image_bytes)} bytes from {actual_path}')
        
        # Run CNN inference
        result = run_cnn_inference(image_bytes)
        print('CNN inference result:')
        print(result)
    else:
        print(f'File not found: {actual_path}')
        # List available files
        print('Available files in dataset:')
        for root, dirs, files in os.walk(r'C:\Users\ACER\Desktop\final project\ai_models\dataset'):
            for f in files:
                print('  ', os.path.join(root, f))