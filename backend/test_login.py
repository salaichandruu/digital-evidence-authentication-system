import requests
import json

url = "http://127.0.0.1:8000/api/auth/login/"
headers = {"Content-Type": "application/json"}
data = {"username": "admin", "password": "admin123"}

response = requests.post(url, headers=headers, json=data)
print("Status:", response.status_code)
print("Response:", response.json())