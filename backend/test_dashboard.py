import requests
import json

BASE = "http://127.0.0.1:8000/api"
headers = {"Content-Type": "application/json"}

# Login as admin first
print("=== Logging in as Admin ===")
login_resp = requests.post(f"{BASE}/auth/login/", json={"username": "admin", "password": "Admin123!"})
tokens = login_resp.json()
access_token = tokens['access']
print(f"Admin token obtained: {access_token[:50]}...")

headers_auth = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}

# Test dashboard admin
print("\n=== Admin Dashboard ===")
resp = requests.get(f"{BASE}/dashboard/", headers=headers_auth)
print(f"Status: {resp.status_code}")
if resp.status_code == 200:
    data = resp.json()
    print(f"Stats: {data.get('stats')}")
    print(f"CNN model: {data.get('cnn_model')}")
    print(f"User stats: {data.get('user_stats')}")
    print(f"Recent activities count: {len(data.get('recent_activities', []))}")
    print(f"Evidence type distribution: {len(data.get('evidence_type_distribution', []))}")

# Test investigator dashboard
print("\n=== Logging in as Investigator ===")
login_resp2 = requests.post(f"{BASE}/auth/login/", json={"username": "investigator", "password": "Investigator123!"})
tokens2 = login_resp2.json()
access_token2 = tokens2['access']
headers_auth2 = {"Authorization": f"Bearer {access_token2}", "Content-Type": "application/json"}

print("\n=== Investigator Dashboard ===")
resp2 = requests.get(f"{BASE}/dashboard/investigator/", headers=headers_auth2)
print(f"Status: {resp2.status_code}")
if resp2.status_code == 200:
    data2 = resp2.json()
    print(f"Stats: {data2.get('stats')}")
    print(f"CNN model: {data2.get('cnn_model')}")
    print(f"User stats: {data2.get('user_stats')}")
    print(f"Recent activities count: {len(data2.get('recent_activities', []))}")