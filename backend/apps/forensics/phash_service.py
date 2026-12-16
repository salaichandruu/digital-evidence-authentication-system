import io
import imagehash
from PIL import Image


def compute_phash_from_bytes(image_bytes: bytes) -> str:
    """Compute 64-bit perceptual hash (pHash) hex string from raw image bytes."""
    with Image.open(io.BytesIO(image_bytes)) as img:
        return str(imagehash.phash(img.convert("RGB")))


def compare_phashes(phash_a: str, phash_b: str) -> dict:
    """Compare two hex pHash strings using Hamming distance."""
    h1 = imagehash.hex_to_hash(phash_a)
    h2 = imagehash.hex_to_hash(phash_b)
    distance = int(h1 - h2)
    bit_length = len(h1.hash.flatten()) or 64
    similarity = max(0.0, round((1.0 - (distance / bit_length)) * 100.0, 2))
    is_similar = distance <= 10

    if distance == 0:
        obs = "Perceptual hashes are identical (0-bit Hamming distance), indicating visually identical content."
    elif is_similar:
        obs = f"Images are visually similar ({similarity}% similarity, Hamming distance={distance})."
    else:
        obs = f"Images appear visually distinct ({similarity}% similarity, Hamming distance={distance})."

    return {
        "phash_value": phash_a,
        "compared_phash_value": phash_b,
        "hamming_distance": distance,
        "similarity_percentage": similarity,
        "is_visually_similar": is_similar,
        "observations": obs,
    }
