import mimetypes
import os
import uuid
from pathlib import Path
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from apps.custody.models import ChainOfCustody, Notification
from apps.custody.services import create_notification, log_audit, record_custody
from .crypto_service import (
    compute_sha256,
    decrypt_bytes_aes256_gcm,
    encrypt_bytes_aes256_gcm,
    resolve_safe_media_path,
)
from .models import EncryptionRecord, EvidenceFile, EvidenceHash

User = get_user_model()

ALLOWED_EXTENSIONS = {
    "jpg": EvidenceFile.FileCategory.IMAGE,
    "jpeg": EvidenceFile.FileCategory.IMAGE,
    "png": EvidenceFile.FileCategory.IMAGE,
    "webp": EvidenceFile.FileCategory.IMAGE,
    "mp4": EvidenceFile.FileCategory.VIDEO,
    "avi": EvidenceFile.FileCategory.VIDEO,
    "mov": EvidenceFile.FileCategory.VIDEO,
    "mp3": EvidenceFile.FileCategory.AUDIO,
    "wav": EvidenceFile.FileCategory.AUDIO,
    "pdf": EvidenceFile.FileCategory.DOCUMENT,
    "doc": EvidenceFile.FileCategory.DOCUMENT,
    "docx": EvidenceFile.FileCategory.DOCUMENT,
    "csv": EvidenceFile.FileCategory.DATA,
    "txt": EvidenceFile.FileCategory.DATA,
}


def validate_uploaded_file(uploaded_file) -> tuple[str, str, str]:
    filename = os.path.basename(uploaded_file.name or "evidence.bin")
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '.{ext}'. Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS.keys()))}"
        )
    if uploaded_file.size > settings.MAX_UPLOAD_SIZE_BYTES:
        raise ValueError(
            f"File '{filename}' exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB."
        )
    if uploaded_file.size == 0:
        raise ValueError(f"File '{filename}' is empty.")

    mime_type = uploaded_file.content_type or mimetypes.guess_type(filename)[0] or "application/octet-stream"
    return filename, ext, mime_type


@transaction.atomic
def store_encrypted_evidence(investigation, uploaded_file, user, description: str = "", request=None) -> EvidenceFile:
    filename, ext, mime_type = validate_uploaded_file(uploaded_file)
    raw_bytes = uploaded_file.read()
    sha256_hex = compute_sha256(raw_bytes)
    ciphertext, nonce_b64 = encrypt_bytes_aes256_gcm(raw_bytes)

    storage_dir = Path(settings.MEDIA_ROOT) / "evidence_encrypted"
    storage_dir.mkdir(parents=True, exist_ok=True)
    enc_filename = f"{uuid.uuid4().hex}.enc"
    rel_path = f"evidence_encrypted/{enc_filename}"
    abs_path = resolve_safe_media_path(rel_path)
    abs_path.write_bytes(ciphertext)

    evidence = EvidenceFile.objects.create(
        investigation=investigation,
        uploaded_by=user,
        original_filename=filename,
        file_extension=ext,
        file_category=ALLOWED_EXTENSIONS[ext],
        mime_type=mime_type,
        file_size=len(raw_bytes),
        encrypted_file_path=rel_path,
        is_encrypted=True,
        integrity_status=EvidenceFile.IntegrityStatus.VERIFIED,
        description=description,
    )

    EvidenceHash.objects.create(
        evidence=evidence,
        algorithm="SHA-256",
        original_hash=sha256_hex,
        latest_verified_hash=sha256_hex,
        verification_status=EvidenceHash.VerificationStatus.VERIFIED,
        last_verified_at=timezone.now(),
        verified_by=user,
    )

    EncryptionRecord.objects.create(
        evidence=evidence,
        algorithm="AES-256-GCM",
        nonce_b64=nonce_b64,
        key_version="v1",
    )

    record_custody(
        evidence=evidence,
        actor=user,
        action=ChainOfCustody.Action.EVIDENCE_UPLOADED,
        details=f"Uploaded '{filename}' ({len(raw_bytes)} bytes), SHA-256={sha256_hex}, encrypted at rest with AES-256-GCM.",
        request=request,
    )
    log_audit(
        actor=user,
        action="EVIDENCE_UPLOADED",
        resource_type="EvidenceFile",
        resource_id=evidence.evidence_id,
        details={"filename": filename, "sha256": sha256_hex, "case_id": investigation.case_id},
        request=request,
    )
    return evidence


def decrypt_evidence_bytes(evidence: EvidenceFile, user, request=None, record_custody_event: bool = False) -> bytes:
    enc_path = resolve_safe_media_path(evidence.encrypted_file_path)
    if not enc_path.exists():
        raise FileNotFoundError(f"Encrypted evidence file missing on disk for {evidence.evidence_id}.")

    ciphertext = enc_path.read_bytes()
    enc_record = evidence.encryption_record
    plaintext = decrypt_bytes_aes256_gcm(ciphertext, enc_record.nonce_b64)

    enc_record.last_decrypted_at = timezone.now()
    enc_record.last_decrypted_by = user
    enc_record.decryption_count += 1
    enc_record.save(update_fields=["last_decrypted_at", "last_decrypted_by", "decryption_count", "updated_at"])

    if record_custody_event:
        record_custody(
            evidence=evidence,
            actor=user,
            action=ChainOfCustody.Action.EVIDENCE_DECRYPTED,
            details="Evidence decrypted in memory for authorized forensic processing.",
            request=request,
        )
    return plaintext


def verify_evidence_integrity(evidence: EvidenceFile, user, request=None) -> dict:
    hash_rec = evidence.hash_record
    try:
        plaintext = decrypt_evidence_bytes(evidence, user, request=request, record_custody_event=False)
        current_hash = compute_sha256(plaintext)
        is_match = current_hash == hash_rec.original_hash
    except Exception as exc:
        current_hash = "DECRYPTION_OR_READ_ERROR"
        is_match = False
        error_detail = str(exc)
    else:
        error_detail = ""

    now = timezone.now()
    new_status = (
        EvidenceHash.VerificationStatus.VERIFIED if is_match else EvidenceHash.VerificationStatus.MISMATCH
    )
    hash_rec.latest_verified_hash = current_hash
    hash_rec.last_verified_at = now
    hash_rec.verified_by = user
    hash_rec.verification_status = new_status
    hash_rec.save()

    evidence.integrity_status = (
        EvidenceFile.IntegrityStatus.VERIFIED if is_match else EvidenceFile.IntegrityStatus.MISMATCH
    )
    evidence.save(update_fields=["integrity_status", "updated_at"])

    if is_match:
        record_custody(
            evidence=evidence,
            actor=user,
            action=ChainOfCustody.Action.HASH_VERIFIED,
            details=f"SHA-256 verified: {current_hash}",
            request=request,
        )
    else:
        detail_msg = (
            f"SHA-256 mismatch! Original={hash_rec.original_hash}, Current={current_hash}. {error_detail}"
        )
        record_custody(
            evidence=evidence,
            actor=user,
            action=ChainOfCustody.Action.INTEGRITY_MISMATCH,
            details=detail_msg,
            request=request,
        )
        # Notify lead investigator, uploader, and admins
        recipients = set(User.objects.filter(role="ADMIN", is_active=True))
        recipients.add(evidence.uploaded_by)
        recipients.add(evidence.investigation.lead_investigator)
        for recipient in recipients:
            create_notification(
                recipient=recipient,
                title=f"Integrity Mismatch: {evidence.evidence_id}",
                message=f"Evidence '{evidence.original_filename}' in case {evidence.investigation.case_id} failed SHA-256 verification.",
                severity=Notification.Severity.CRITICAL,
                related_evidence=evidence,
                related_investigation=evidence.investigation,
            )

    log_audit(
        actor=user,
        action="EVIDENCE_HASH_VERIFIED" if is_match else "EVIDENCE_INTEGRITY_MISMATCH",
        resource_type="EvidenceFile",
        resource_id=evidence.evidence_id,
        details={"is_match": is_match, "original_hash": hash_rec.original_hash, "current_hash": current_hash},
        request=request,
    )

    return {
        "evidence_id": evidence.evidence_id,
        "algorithm": hash_rec.algorithm,
        "original_hash": hash_rec.original_hash,
        "current_hash": current_hash,
        "status": new_status,
        "verified_at": now.isoformat(),
        "verified_by": user.username,
    }
