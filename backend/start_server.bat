@echo off
cd "C:\Users\ACER\Desktop\final project\backend"
python manage.py runserver 127.0.0.1:8000 --noreload > "%TEMP%\django_server.log" 2>&1
echo Server started PID: %%