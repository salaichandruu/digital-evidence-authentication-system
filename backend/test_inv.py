import requests

BASE = "http://127.0.0.1:8000/api"
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzk2NjAzOTcwLCJpYXQiOjE3OTY2MDAzNzAsImp0aSI6IjdiNDFmN2NiN2I3MzQ2NDJiMTMyMzE5NTExNzdlYjRkIiwidXNlcl9pZCI6MSwidXNlcm5hbWUiOiJhZG1pbiIsInJvbGUiOiJBRE1JTiJ9.dM7Q5uIso2U0VVb4wSwkUL6NxM69B_XXPUlOxdCPq0g"
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

# Try creating investigation
print("=== Create Investigation ===")
data = {
    "title": "Test Forgery Case",
    "description": "Test case",
    "cybercrime_category": "IMAGE_FORGERY",
    "incident_date": "2026-12-01",
    "status": "OPEN"
}
r = requests.post(f"{BASE}/investigations/", headers=headers, json=data)
print(f"Status: {r.status_code}")
print(f"Response: {r.text[:300]}")