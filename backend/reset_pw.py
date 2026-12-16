import os
import sys

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
sys.path.insert(0, r'C:\Users\ACER\Desktop\final project\backend')

import django
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

# Reset admin password
admin = User.objects.get(username='admin')
admin.set_password('Admin123!')  # Strong password
admin.save()
print('Admin password reset to Admin123!')

# Reset investigator password
inv = User.objects.get(username='investigator')
inv.set_password('Investigator123!')
inv.save()
print('Investigator password reset to Investigator123!')