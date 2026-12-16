import requests

BASE = "http://127.0.0.1:8000/api"
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzk2NjAzOTcwLCJpYXQiOjE3OTY2MDAzNzAsImp0aSI6IjdiNDFmN2NiN2I3MzQ2NDJiMTMyMzE5NTExNzdlYjRkIiwidXNlcl9pZCI6MSwidXNlcm5hbWUiOiJhZG1pbiIsInJvbGUiOiJBRE1JTiJ9.dM7Q5uIso2U0VVb4wSwkUL6NxM69B_XXPUlOxdCPq0g"
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

# First create an investigation and upload evidence
print("=== Create Investigation ===")
data = {
    "title": "Test Forgery Case",
    "description": "Test case for forensic analysis",
    "cybercrime_category": "IMAGE_FORGERY",
    "incident_date": "2026-12-01",
    "status": "OPEN",
    "lead_investigator": 2
}
r = requests.post(f"{BASE}/investigations/", headers=headers, json=data)
print(f"Status: {r.status_code}")
if r.status_code != 201:
    print(f"Response: {r.text[:200]}")
    exit()

inv = r.json()
inv_id = inv.get('id')
print(f"Investigation created: {inv_id}")

# Upload a test image
print("\n=== Upload Test Evidence ===")
test_data = b"TEST IMAGE DATA FOR FORENSIC ANALYSIS - NOT A REAL IMAGE" + b"\x00" * 500
files = {
    'files': ('test_image.jpg', test_data, 'image/jpeg'),
    'investigation': (None, str(inv_id)),
    'description': (None, 'Test image for forensic analysis')
}
r = requests.post(f"{BASE}/evidence/upload/", headers=headers, files=files)
print(f"Upload Status: {r.status_code}")
if r.status_code != 201:
    print(f"Response: {r.text[:200]}")
    exit()

ev = r.json()
print(f"Evidence: {ev}")
if not ev.get('evidence'):
    print("No evidence uploaded, exiting")
    exit()

ev_id = ev['evidence'][0]['evidence_id']
print(f"Evidence ID: {ev_id}")

# Test SHA-256 verification
print(f"\n=== SHA-256 Verification for {ev_id} ===")
r = requests.post(f"{BASE}/evidence/{ev_id}/verify/", headers=headers)
print(f"Verify Status: {r.status_code}")
if r.status_code == 200:
    vdata = r.json()
    print(f"Status: {vdata.get('status')}")
    print(f"Original hash: {vdata.get('original_hash')}")
    print(f"Current hash: {vdata.get('current_hash')}")

# Test metadata analysis
print(f"\n=== Metadata Analysis for {ev_id} ===")
r = requests.post(f"{BASE}/evidence/{ev_id}/analyse/", headers=headers)
print(f"Metadata Analysis Status: {r.status_code}")
if r.status_code == 200:
    mdata = r.json()
    print(f"Keys: {list(mdata.keys())}")
    if 'metadata_analysis' in mdata:
        ma = mdata['metadata_analysis']
        print(f"Algorithm: {ma.get('algorithm')}")
        print(f"Is anomaly: {ma.get('is_anomaly')}")
        print(f"Anomaly score: {ma.get('anomaly_score')}")

# Test CNN status
print(f"\n=== CNN Model Status ===")
r = requests.get(f"{BASE}/forensics/cnn/status/", headers=headers)
print(f"CNN Status: {r.status_code}")
if r.status_code == 200:
    cdata = r.json()
    print(f"Trained: {cdata.get('is_trained')}")
    print(f"Status: {cdata.get('status')}")
    print(f"Version: {cdata.get('model_version')}")

# Test Chain of Custody
print(f"\n=== Chain of Custody Notifications ===")
r = requests.get(f"{BASE}/custody/notifications/?is_read=false", headers=headers)
print(f"Notifications Status: {r.status_code}")
if r.status_code == 200:
    ndata = r.json()
    print(f"Unread count: {ndata.get('count', 0)}")
    print(f"Notifications: {len(ndata.get('results', []))}")

# Test PDF report generation
print(f"\n=== Generate PDF Report ===")
r = requests.post(f"{BASE}/reports/generate/", 
    headers={**headers, "Content-Type": "application/json"},
    json={"investigation_id": inv_id, "title": "Test Forensic Report", "investigator_conclusions": "Test conclusions from investigation"})
print(f"Generate Report Status: {r.status_code}")
if r.status_code == 201:
    report = r.json()
    print(f"Report ID: {report.get('report_id')}")
    print(f"Automated findings: {report.get('automated_findings_summary', {}).get('integrity_status', 'N/A')}")
    
    # Download PDF
    print(f"\n=== Download PDF Report ===")
    r2 = requests.get(f"{BASE}/reports/{report.get('id')}/download/", headers=headers)
    print(f"Download PDF Status: {r2.status_code}")
    if r2.status_code == 200:
        print(f"PDF content type: {r2.headers.get('Content-Type')}")
        print(f"PDF content length: {len(r2.content)}")