import requests
import json

url = "http://127.0.0.1:8000/api/auth/login/"
headers = {"Content-Type": "application/json"}

for username, password in [("admin", "Admin123!"), ("investigator", "Investigator123!")]:
    data = {"username": username, "password": password}
    response = requests.post(url, headers=headers, json=data)
    print(f"{username}: Status={response.status_code}, Response={response.json()}")