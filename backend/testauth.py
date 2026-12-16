import os
import sys

# Set up Django
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
sys.path.insert(0, r'C:\Users\ACER\Desktop\final project\backend')

import django
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

for u in User.objects.all():
    print(f'{u.username}: is_active={u.is_active}, is_staff={u.is_staff}, role={u.role}')