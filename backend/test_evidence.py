import requests
import json

BASE = "http://127.0.0.1:8000/api"

# First login as investigator
print("=== Login as Investigator ===")
login_resp = requests.post(f"{BASE}/auth/login/", json={"username": "investigator", "password": "Investigator123!"})
tokens = login_resp.json()
access_token = tokens['access']
headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}

# Get investigations
print("\n=== Get Investigations ===")
resp = requests.get(f"{BASE}/investigations/", headers=headers)
print(f"Status: {resp.status_code}")
if resp.status_code == 200:
    data = resp.json()
    print(f"Investigations count: {data.get('count', 0)}")
    if data.get('results'):
        inv = data['results'][0]
        print(f"First investigation: {inv.get('case_id')} - {inv.get('title')}")

# Evidence upload - create a small test file
print("\n=== Create Test Evidence File ===")
# Create a small test file in binary
test_data = b"Test forensic evidence file for unit testing" + b"\x00" * 100

# We need to first create an investigation or use existing one
# Let's check if we can upload to an investigation
inv_resp = requests.get(f"{BASE}/investigations/", headers=headers)
if inv_resp.status_code == 200 and inv_resp.json().get('results'):
    inv_id = inv_resp.json()['results'][0]['id']
    print(f"Using investigation ID: {inv_id}")
    
    # Upload a small text file
    files = {
        'files': ('test_evidence.txt', test_data, 'text/plain'),
        'investigation': (None, str(inv_id)),
        'description': (None, 'Test evidence upload')
    }
    up_resp = requests.post(f"{BASE}/evidence/upload/", headers=headers, files=files)
    print(f"Upload Status: {up_resp.status_code}")
    if up_resp.status_code == 201:
        data = up_resp.json()
        print(f"Uploaded evidence ID: {data.get('evidence', [{}])[0].get('evidence_id') if data.get('evidence') else 'N/A'}")
        print(f"Errors: {data.get('errors', [])}")
        print(f"Uploaded count: {data.get('uploaded_count', 0)}")
        
        # Verify evidence integrity
        ev_id = data['evidence'][0]['evidence_id'] if data.get('evidence') else None
        if ev_id:
            print(f"\n=== Verify Evidence Integrity for {ev_id} ===")
            verify_resp = requests.post(f"{BASE}/evidence/{ev_id}/verify/", headers=headers)
            print(f"Verify Status: {verify_resp.status_code}")
            if verify_resp.status_code == 200:
                vdata = verify_resp.json()
                print(f"Original hash: {vdata.get('original_hash')}")
                print(f"Current hash: {vdata.get('current_hash')}")
                print(f"Status: {vdata.get('status')}")
            
            # Download evidence
            print(f"\n=== Download Evidence {ev_id} ===")
            dl_resp = requests.get(f"{BASE}/evidence/{ev_id}/download/", headers=headers)
            print(f"Download Status: {dl_resp.status_code}")
            if dl_resp.status_code == 200:
                print(f"Content type: {dl_resp.headers.get('Content-Type')}")
                print(f"Content length: {len(dl_resp.content)}")