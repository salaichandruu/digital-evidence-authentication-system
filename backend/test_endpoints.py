import requests

BASE = "http://127.0.0.1:8000/api"

# Test home endpoint
print("=== Testing Home Endpoint ===")
r = requests.get(f"{BASE}/")
print(f"Status: {r.status_code}")
print(f"Response: {r.text[:200]}")

# Test with auth
print("\n=== Testing Endpoints with Admin Token ===")
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzk2NjAzOTcwLCJpYXQiOjE3OTY2MDAzNzAsImp0aSI6IjdiNDFmN2NiN2I3MzQ2NDJiMTMyMzE5NTExNzdlYjRkIiwidXNlcl9pZCI6MSwidXNlcm5hbWUiOiJhZG1pbiIsInJvbGUiOiJBRE1JTiJ9.dM7Q5uIso2U0VVb4wSwkUL6NxM69B_XXPUlOxdCPq0g"

headers = {"Authorization": f"Bearer {token}"}

endpoints = [
    "/auth/profile/",
    "/dashboard/",
    "/dashboard/investigator/",
    "/investigations/",
    "/evidence/",
    "/custody/notifications/?is_read=false",
]

for ep in endpoints:
    r = requests.get(f"{BASE}{ep}", headers=headers)
    print(f"{ep}: Status={r.status_code}", end="")
    if r.status_code == 200:
        print(f", count={len(r.json()) if isinstance(r.json(), list) else 'data'}")
    else:
        print(f", error={r.json().get('detail', 'N/A')[:50] if r.headers.get('content-type', '').startswith('application/json') else 'non-JSON'}")