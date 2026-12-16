import requests
import json

# Test with investigator user
url = "http://127.0.0.1:8000/api/auth/login/"
headers = {"Content-Type": "application/json"}

for username, password in [("admin", "admin123"), ("investigator", "investigator123")]:
    data = {"username": username, "password": password}
    response = requests.post(url, headers=headers, json=data)
    print(f"{username}: Status={response.status_code}, Response={response.json()}")