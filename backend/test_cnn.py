import os
import django

os.chdir(r'c:\\Users\\ACER\\Desktop\\final project\\backend')
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
django.setup()

from apps.forensics.cnn_service import get_cnn_model_info

available, version = get_cnn_model_info()
print(f'CNN Model Available: {available}')
print(f'CNN Model Version: {version}')