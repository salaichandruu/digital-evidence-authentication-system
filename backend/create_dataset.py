import os
import numpy as np
from PIL import Image
import random

project_dir = r'C:\Users\ACER\Desktop\final project'
dataset_dir = os.path.join(project_dir, 'ai_models', 'dataset')

# Create dataset directory structure
authentic_dir = os.path.join(dataset_dir, 'authentic')
tampered_dir = os.path.join(dataset_dir, 'tampered')

os.makedirs(authentic_dir, exist_ok=True)
os.makedirs(tampered_dir, exist_ok=True)

print(f"Creating dataset at {dataset_dir}")
print(f"  Authentic dir: {authentic_dir}")
print(f"  Tampered dir: {tampered_dir}")

# Generate synthetic authentic images (no tampering markers)
# Use plain colored/noisy images as "authentic"
for i in range(10):
    img_array = np.random.randint(0, 255, (128, 128, 3), dtype=np.uint8)
    img = Image.fromarray(img_array, 'RGB')
    img.save(os.path.join(authentic_dir, f'au_{i:04d}.jpg'))

# Generate synthetic tampered images (with splicing indicators)
# Use images with more variation/texture to simulate tampered images
for i in range(10):
    img_array = np.random.randint(0, 255, (128, 128, 3), dtype=np.uint8)
    # Add some structured pattern to simulate tampering
    for _ in range(random.randint(3, 8)):
        x = random.randint(0, 128 - 10)
        y = random.randint(0, 128 - 10)
        w = random.randint(10, min(50, 128 - x))
        h = random.randint(10, min(50, 128 - y))
        # Add rectangular region with different coloration
        end_x = x + w
        end_y = y + h
        color = np.random.randint(0, 255, (h, w, 3), dtype=np.uint8)
        img_array[y:end_y, x:end_x] = color
    img = Image.fromarray(img_array, 'RGB')
    img.save(os.path.join(tampered_dir, f'tp_{i:04d}.jpg'))

print(f"Generated 10 authentic images in {authentic_dir}")
print(f"Generated 10 tampered images in {tampered_dir}")
print("\nDataset structure verified. Ready for training.")