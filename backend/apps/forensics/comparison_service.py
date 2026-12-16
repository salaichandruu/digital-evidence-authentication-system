from .ela_service import run_ela_on_image_bytes
from .metadata_service import extract_file_metadata
from .phash_service import compare_phashes, compute_phash_from_bytes
from .video_service import run_video_forensics


def compare_two_evidence_files(evidence_a, bytes_a: bytes, evidence_b, bytes_b: bytes) -> dict:
    hash_a = evidence_a.hash_record.original_hash
    hash_b = evidence_b.hash_record.original_hash
    sha256_match = hash_a == hash_b

    phash_similarity = None
    ela_diff_score = None
    video_frame_comparison = {}

    if evidence_a.file_category == "IMAGE" and evidence_b.file_category == "IMAGE":
        ph_a = compute_phash_from_bytes(bytes_a)
        ph_b = compute_phash_from_bytes(bytes_b)
        ph_cmp = compare_phashes(ph_a, ph_b)
        phash_similarity = ph_cmp["similarity_percentage"]

        ela_a = run_ela_on_image_bytes(bytes_a)
        ela_b = run_ela_on_image_bytes(bytes_b)
        ela_diff_score = round(abs(ela_a["mean_error"] - ela_b["mean_error"]), 4)

    elif evidence_a.file_category == "VIDEO" and evidence_b.file_category == "VIDEO":
        vid_a = run_video_forensics(bytes_a, f"cmp_{evidence_a.evidence_id}", evidence_a.file_extension, max_frames=4)
        vid_b = run_video_forensics(bytes_b, f"cmp_{evidence_b.evidence_id}", evidence_b.file_extension, max_frames=4)
        video_frame_comparison = {
            "evidence_a": {
                "duration_seconds": vid_a["duration_seconds"],
                "fps": vid_a["fps"],
                "frame_count": vid_a["frame_count"],
                "resolution": f"{vid_a['width']}x{vid_a['height']}",
            },
            "evidence_b": {
                "duration_seconds": vid_b["duration_seconds"],
                "fps": vid_b["fps"],
                "frame_count": vid_b["frame_count"],
                "resolution": f"{vid_b['width']}x{vid_b['height']}",
            },
        }

    meta_a = extract_file_metadata(evidence_a, bytes_a)
    meta_b = extract_file_metadata(evidence_b, bytes_b)

    all_keys = set(meta_a["extracted_metadata"].keys()) | set(meta_b["extracted_metadata"].keys())
    metadata_differences = {}
    for k in sorted(all_keys):
        va = meta_a["extracted_metadata"].get(k)
        vb = meta_b["extracted_metadata"].get(k)
        if va != vb:
            metadata_differences[k] = {"evidence_a": va, "evidence_b": vb}

    if evidence_a.file_size != evidence_b.file_size:
        metadata_differences["file_size_bytes"] = {
            "evidence_a": evidence_a.file_size,
            "evidence_b": evidence_b.file_size,
        }

    summary_parts = [
        f"SHA-256 Match: {'YES (Exact Bitwise Match)' if sha256_match else 'NO (Files Differ)'}."
    ]
    if phash_similarity is not None:
        summary_parts.append(f"pHash Similarity: {phash_similarity}%.")
    if ela_diff_score is not None:
        summary_parts.append(f"Mean ELA Delta: {ela_diff_score}.")
    summary_parts.append(f"Metadata differences found in {len(metadata_differences)} field(s).")

    return {
        "sha256_match": sha256_match,
        "phash_similarity": phash_similarity,
        "ela_diff_score": ela_diff_score,
        "metadata_differences": metadata_differences,
        "video_frame_comparison": video_frame_comparison,
        "comparison_summary": " ".join(summary_parts),
    }
