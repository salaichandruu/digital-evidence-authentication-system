import base64
import hashlib
import os
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings


def _get_aes_key() -> bytes:
    raw = getattr(settings, "AES_MASTER_KEY", "") or os.environ.get("AES_MASTER_KEY", "")
    if not raw:
        raise RuntimeError(
            "AES_MASTER_KEY is not configured. Set a 32-byte base64 key in backend/.env."
        )
    key = base64.b64decode(raw)
    if len(key) != 32:
        raise RuntimeError("AES_MASTER_KEY must decode to exactly 32 bytes (256 bits) for AES-256-GCM.")
    return key


def compute_sha256(data: bytes) -> str:
    """Compute hex-encoded SHA-256 digest of raw bytes."""
    return hashlib.sha256(data).hexdigest()


def encrypt_bytes_aes256_gcm(plaintext: bytes) -> tuple[bytes, str]:
    """
    Encrypt bytes using AES-256-GCM.
    Returns (ciphertext_with_tag, base64_nonce).
    """
    key = _get_aes_key()
    nonce = os.urandom(12)
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)
    return ciphertext, base64.b64encode(nonce).decode("ascii")


def decrypt_bytes_aes256_gcm(ciphertext: bytes, nonce_b64: str) -> bytes:
    """Decrypt AES-256-GCM ciphertext using stored base64 nonce."""
    key = _get_aes_key()
    nonce = base64.b64decode(nonce_b64)
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(nonce, ciphertext, None)


def resolve_safe_media_path(relative_path: str) -> Path:
    """Resolve a media-relative path safely preventing directory traversal."""
    media_root = Path(settings.MEDIA_ROOT).resolve()
    target = (media_root / relative_path).resolve()
    if media_root not in target.parents and target != media_root:
        raise ValueError("Unsafe file path detected.")
    return target
