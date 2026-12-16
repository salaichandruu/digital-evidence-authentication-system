import requests

BASE = "http://127.0.0.1:8000/api"

token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzk2NjAzOTcwLCJpYXQiOjE3OTY2MDAzNzAsImp0aSI6IjdiNDFmN2NiN2I3MzQ2NDJiMTMyMzE5NTExNzdlYjRkIiwidXNlcl9pZCI6MSwidXNlcm5hbWUiOiJhZG1pbiIsInJvbGUiOiJBRE1JTiJ9.dM7Q5uIso2U0VVb4wSwkUL6NxM69B_XXPUlOxdCPq0g"

headers = {"Authorization": f"Bearer {token}"}

endpoints = [
    "/auth/profile/",
    "/dashboard/admin/",
    "/dashboard/investigator/",
    "/investigations/",
    "/evidence/",
    "/custody/notifications/",
]

for ep in endpoints:
    r = requests.get(f"{BASE}{ep}", headers=headers)
    print(f"{ep}: Status={r.status_code}", end="")
    if r.status_code == 200:
        data = r.json()
        if isinstance(data, dict):
            keys = list(data.keys())
            print(f", keys={keys[:3]}...")
        elif isinstance(data, list):
            print(f", items={len(data)}")
        else:
            print()
    else:
        print(f", error={r.json().get('detail', 'N/A')[:60]}")