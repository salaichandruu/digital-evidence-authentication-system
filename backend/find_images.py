import os

project_dir = r'C:\Users\ACER\Desktop\final project'
image_files = []

for root, dirs, files in os.walk(project_dir):
    for f in files:
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tif')):
            full_path = os.path.join(root, f)
            image_files.append(full_path)
            print(full_path)

print(f"\nTotal image files found: {len(image_files)}")