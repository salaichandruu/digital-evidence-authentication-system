import io
import os
import tempfile
import cv2
import numpy as np
import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APIClient

from apps.accounts.models import InvestigatorProfile
from apps.custody.models import ChainOfCustody
from apps.evidence.crypto_service import resolve_safe_media_path

os.environ["DJANGO_TEST_DB"] = "sqlite"

User = get_user_model()


def _make_test_image_bytes(color=(30, 120, 210)) -> bytes:
    img = Image.new("RGB", (160, 120), color=color)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=95)
    return buf.getvalue()


def _make_test_video_bytes() -> bytes:
    with tempfile.NamedTemporaryFile(suffix=".avi", delete=False) as tmp:
        path = tmp.name
    try:
        fourcc = cv2.VideoWriter_fourcc(*"MJPG")
        out = cv2.VideoWriter(path, fourcc, 10.0, (128, 96))
        for i in range(6):
            frame = np.full((96, 128, 3), (i * 30, 100, 200), dtype=np.uint8)
            out.write(frame)
        out.release()
        with open(path, "rb") as f:
            return f.read()
    finally:
        if os.path.exists(path):
            os.remove(path)


@pytest.mark.django_db
def test_complete_forensic_workflow(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path

    # 1. Create Admin and Investigator
    admin = User.objects.create_superuser(
        username="admin_test", email="admin@test.local", password="Password@123", role="ADMIN"
    )
    InvestigatorProfile.objects.create(user=admin, badge_number="ADM-9001")

    inv = User.objects.create_user(
        username="inv_test", email="inv@test.local", password="Password@123", role="INVESTIGATOR"
    )
    InvestigatorProfile.objects.create(user=inv, badge_number="INV-9001")

    client = APIClient()

    # 2. Admin login & Investigator login
    res_admin = client.post("/api/auth/login/", {"username": "admin_test", "password": "Password@123"})
    assert res_admin.status_code == 200
    admin_token = res_admin.data["access"]

    res_inv = client.post("/api/auth/login/", {"username": "inv_test", "password": "Password@123"})
    assert res_inv.status_code == 200
    inv_token = res_inv.data["access"]

    # 3. Role permissions check
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {inv_token}")
    assert client.get("/api/auth/users/").status_code == 403
    assert client.get("/api/dashboard/admin/").status_code == 403

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_token}")
    assert client.get("/api/auth/users/").status_code == 200
    assert client.get("/api/dashboard/admin/").status_code == 200

    # 4. Investigation creation (as Investigator)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {inv_token}")
    case_res = client.post(
        "/api/investigations/",
        {
            "title": "Tampered Photo Evidence Case",
            "description": "Suspected image splicing in cyber fraud.",
            "cybercrime_category": "IMAGE_FORGERY",
            "incident_date": "2026-12-01",
            "lead_investigator": inv.id,
        },
        format="json",
    )
    assert case_res.status_code == 201
    case_id = case_res.data["id"]

    # 5. Evidence Upload (2 images + 1 video)
    img1 = SimpleUploadedFile("evidence1.jpg", _make_test_image_bytes((30, 120, 210)), content_type="image/jpeg")
    img2 = SimpleUploadedFile("evidence2.jpg", _make_test_image_bytes((32, 122, 210)), content_type="image/jpeg")
    vid1 = SimpleUploadedFile("clip.avi", _make_test_video_bytes(), content_type="video/x-msvideo")

    up_res = client.post(
        "/api/evidence/upload/",
        {"investigation": case_id, "files": [img1, img2, vid1], "description": "Lab test batch"},
        format="multipart",
    )
    assert up_res.status_code == 201
    assert up_res.data["uploaded_count"] == 3
    ev1_id = up_res.data["evidence"][0]["id"]
    ev2_id = up_res.data["evidence"][1]["id"]
    vid_id = up_res.data["evidence"][2]["id"]

    # 6. SHA-256 Verification (Verified)
    ver_res = client.post(f"/api/evidence/{ev1_id}/verify/")
    assert ver_res.status_code == 200
    assert ver_res.data["status"] == "INTEGRITY_VERIFIED"

    # 7. Image Forensics (ELA + pHash + CNN)
    img_an = client.post("/api/forensics/image-analysis/", {"evidence_id": ev1_id, "quality": 90}, format="json")
    assert img_an.status_code == 201
    assert img_an.data["ela_result"]["mean_error"] >= 0
    assert len(img_an.data["phash_result"]["phash_value"]) > 0
    assert img_an.data["cnn_prediction"]["model_status"] in ("TRAINED", "MODEL_NOT_TRAINED")

    # 8. pHash Two-Image Comparison
    ph_cmp = client.post(
        "/api/forensics/phash/",
        {"evidence_id": ev1_id, "compared_evidence_id": ev2_id},
        format="json",
    )
    assert ph_cmp.status_code == 201
    assert ph_cmp.data["similarity_percentage"] is not None

    # 9. Video Frame Extraction
    vid_an = client.post("/api/forensics/video-analysis/", {"evidence_id": vid_id, "max_frames": 4}, format="json")
    assert vid_an.status_code == 201
    assert vid_an.data["extracted_frame_count"] > 0

    # 10. Metadata & Isolation Forest
    meta_an = client.post("/api/forensics/metadata-analysis/", {"evidence_id": ev1_id}, format="json")
    assert meta_an.status_code == 201
    assert meta_an.data["anomaly_result"]["algorithm"] == "IsolationForest"

    # 11. Cross-Evidence Comparison
    cmp_res = client.post(
        "/api/forensics/compare/",
        {"evidence_a_id": ev1_id, "evidence_b_id": ev2_id},
        format="json",
    )
    assert cmp_res.status_code == 201

    # 12. Chain of Custody append-only verification
    cust_res = client.get(f"/api/custody/evidence/{ev1_id}/")
    assert cust_res.status_code == 200
    assert len(cust_res.data) >= 3
    first_custody = ChainOfCustody.objects.first()
    with pytest.raises(ValueError):
        first_custody.details = "tampered"
        first_custody.save()
    with pytest.raises(ValueError):
        first_custody.delete()

    # 13. PDF Report Generation & Download
    rpt_res = client.post(
        "/api/reports/generate/",
        {
            "investigation_id": case_id,
            "evidence_id": ev1_id,
            "title": "Test Forensic Report",
            "investigator_conclusions": "Automated indicators reviewed.",
        },
        format="json",
    )
    assert rpt_res.status_code == 201
    rpt_id = rpt_res.data["id"]
    dl_res = client.get(f"/api/reports/{rpt_id}/download/")
    assert dl_res.status_code == 200
    assert dl_res["Content-Type"] == "application/pdf"

    # 14. Investigator Dashboard & Swagger Schema
    dash_res = client.get("/api/dashboard/investigator/")
    assert dash_res.status_code == 200
    assert dash_res.data["stats"]["total_investigations"] == 1
    assert dash_res.data["stats"]["total_evidence"] == 3
    assert client.get("/api/schema/").status_code == 200

    # 15. Simulate encrypted file tampering -> INTEGRITY_MISMATCH
    from apps.evidence.models import EvidenceFile
    ev1 = EvidenceFile.objects.get(pk=ev1_id)
    enc_path = resolve_safe_media_path(ev1.encrypted_file_path)
    enc_path.write_bytes(b"corrupted-bytes")
    mismatch_res = client.post(f"/api/evidence/{ev1_id}/verify/")
    assert mismatch_res.status_code == 200
    assert mismatch_res.data["status"] == "INTEGRITY_MISMATCH"
