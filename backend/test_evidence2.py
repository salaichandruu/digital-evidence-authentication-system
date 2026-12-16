import requests
import json

BASE = "http://127.0.0.1:8000/api"

# First login as investigator
print("=== Login as Investigator ===")
login_resp = requests.post(f"{BASE}/auth/login/", json={"username": "investigator", "password": "Investigator123!"})
tokens = login_resp.json()
access_token = tokens['access']
headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}

# Create an investigation first
print("\n=== Create Investigation ===")
inv_data = {
    "title": "Test Forgery Case",
    "description": "Test case for evidence upload and verification",
    "cybercrime_category": "IMAGE_FORGERY",
    "incident_date": "2026-12-01",
    "status": "OPEN"
}
resp = requests.post(f"{BASE}/investigations/", headers=headers, json=inv_data)
print(f"Create Investigation Status: {resp.status_code}")
if resp.status_code == 201:
    inv = resp.json()
    print(f"Case ID: {inv.get('case_id')}")
    print(f"Investigation ID: {inv.get('id')}")
    inv_id = inv.get('id')
    
    # Now upload evidence
    print("\n=== Upload Evidence ===")
    test_data = b"Test forensic evidence file for unit testing SHA-256 and AES-256" + b"\x00" * 100
    
    files = {
        'files': ('test_evidence.txt', test_data, 'text/plain'),
        'investigation': (None, str(inv_id)),
        'description': (None, 'Test evidence for forensic analysis')
    }
    up_resp = requests.post(f"{BASE}/evidence/upload/", headers=headers, files=files)
    print(f"Upload Status: {up_resp.status_code}")
    if up_resp.status_code == 201:
        data = up_resp.json()
        print(f"Uploaded evidence ID: {data.get('evidence', [{}])[0].get('evidence_id') if data.get('evidence') else 'N/A'}")
        print(f"Errors: {data.get('errors', [])}")
        print(f"Uploaded count: {data.get('uploaded_count', 0)}")
        
        # Get evidence ID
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
                print(f"Verified by: {vdata.get('verified_by')}")
            
            # Test evidence list
            print(f"\n=== List Evidence ===")
            list_resp = requests.get(f"{BASE}/evidence/", headers=headers)
            print(f"List Status: {list_resp.status_code}")
            if list_resp.status_code == 200:
                ldata = list_resp.json()
                print(f"Evidence count: {ldata.get('count', 0)}")
            
            # Test evidence preview
            print(f"\n=== Preview Evidence {ev_id} ===")
            pre_resp = requests.get(f"{BASE}/evidence/{ev_id}/preview/", headers=headers)
            print(f"Preview Status: {pre_resp.status_code}")
            
            # Test metadata analysis
            print(f"\n=== Metadata Analysis for {ev_id} ===")
            meta_resp = requests.post(f"{BASE}/evidence/{ev_id}/analyse/", headers=headers)
            print(f"Metadata Analysis Status: {meta_resp.status_code}")
            if meta_resp.status_code == 200:
                mdata = meta_resp.json()
                print(f"Keys: {list(mdata.keys())}")
                if 'metadata_analysis' in mdata:
                    ma = mdata['metadata_analysis']
                    print(f"Extracted metadata fields: {len(ma.get('extracted_metadata', {}))}")