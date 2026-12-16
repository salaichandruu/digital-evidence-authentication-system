import io
import os
import tempfile
import cv2
import numpy as np
from PIL import ExifTags, Image
from pypdf import PdfReader
from sklearn.ensemble import IsolationForest


def _sanitize_json_value(val):
    if isinstance(val, (str, int, float, bool)) or val is None:
        return val
    if isinstance(val, bytes):
        return val.decode("utf-8", errors="replace")[:200]
    if isinstance(val, (list, tuple)):
        return [_sanitize_json_value(v) for v in val[:50]]
    if isinstance(val, dict):
        return {str(k): _sanitize_json_value(v) for k, v in val.items()}
    return str(val)


def extract_file_metadata(evidence, raw_bytes: bytes) -> dict:
    file_props = {
        "evidence_id": evidence.evidence_id,
        "original_filename": evidence.original_filename,
        "file_extension": evidence.file_extension,
        "file_category": evidence.file_category,
        "mime_type": evidence.mime_type,
        "file_size_bytes": evidence.file_size,
        "uploaded_at": evidence.uploaded_at.isoformat(),
    }
    extracted = {}
    exif_data = {}

    if evidence.file_category == "IMAGE":
        with Image.open(io.BytesIO(raw_bytes)) as img:
            extracted["format"] = img.format
            extracted["mode"] = img.mode
            extracted["width"] = img.width
            extracted["height"] = img.height
            extracted["aspect_ratio"] = round(img.width / max(1, img.height), 4)
            if "dpi" in img.info:
                extracted["dpi"] = _sanitize_json_value(img.info["dpi"])

            raw_exif = img.getexif()
            if raw_exif:
                for tag_id, value in raw_exif.items():
                    tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
                    exif_data[str(tag_name)] = _sanitize_json_value(value)

    elif evidence.file_category == "VIDEO":
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=f".{evidence.file_extension}", delete=False) as tmp:
                tmp.write(raw_bytes)
                tmp_path = tmp.name
            cap = cv2.VideoCapture(tmp_path)
            if cap.isOpened():
                fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
                fc = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
                h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
                fourcc_int = int(cap.get(cv2.CAP_PROP_FOURCC) or 0)
                codec = "".join([chr((fourcc_int >> 8 * i) & 0xFF) for i in range(4)]).strip("\x00")
                extracted.update(
                    {
                        "width": w,
                        "height": h,
                        "fps": round(fps, 2),
                        "frame_count": fc,
                        "duration_seconds": round(fc / fps, 2) if fps > 0 and fc > 0 else 0.0,
                        "codec": codec or "unknown",
                    }
                )
            cap.release()
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

    elif evidence.file_extension == "pdf":
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            extracted["page_count"] = len(reader.pages)
            if reader.metadata:
                for k, v in reader.metadata.items():
                    extracted[str(k).lstrip("/")] = _sanitize_json_value(v)
        except Exception as exc:
            extracted["pdf_parse_note"] = f"Partial PDF metadata read: {exc}"

    elif evidence.file_extension in ("csv", "txt"):
        text = raw_bytes.decode("utf-8", errors="replace")
        lines = text.splitlines()
        extracted["line_count"] = len(lines)
        extracted["character_count"] = len(text)

    return {
        "file_properties": file_props,
        "extracted_metadata": extracted,
        "exif_data": exif_data,
    }


def _build_feature_vector(file_size: int, extracted: dict, exif_data: dict) -> list[float]:
    width = float(extracted.get("width", 0) or 0)
    height = float(extracted.get("height", 0) or 0)
    aspect = float(width / height) if height > 0 else 0.0
    exif_count = float(len(exif_data))
    has_software = 1.0 if any("software" in k.lower() for k in exif_data.keys()) else 0.0
    duration = float(extracted.get("duration_seconds", 0) or 0)
    fps = float(extracted.get("fps", 0) or 0)
    return [float(file_size), width, height, aspect, exif_count, has_software, duration, fps]


def run_isolation_forest_anomaly(evidence, metadata_dict: dict, historical_records: list[dict]) -> dict:
    """
    Run Isolation Forest on numerical metadata features.
    Never claims that missing or modified metadata proves tampering.
    """
    extracted = metadata_dict["extracted_metadata"]
    exif_data = metadata_dict["exif_data"]
    current_vec = _build_feature_vector(evidence.file_size, extracted, exif_data)

    normal_obs = []
    unusual_obs = []

    if evidence.file_category == "IMAGE":
        if exif_data:
            normal_obs.append(f"EXIF metadata present with {len(exif_data)} tag(s).")
        else:
            unusual_obs.append("No EXIF metadata tags found (common when images are stripped by messaging apps or editors).")
        if any("software" in k.lower() for k in exif_data.keys()):
            unusual_obs.append(f"Software tag detected in EXIF: {exif_data.get('Software', 'present')}.")
        if extracted.get("width") and extracted.get("height"):
            normal_obs.append(f"Image dimensions: {extracted['width']}x{extracted['height']}.")
    else:
        normal_obs.append(f"File size: {evidence.file_size} bytes, MIME: {evidence.mime_type}.")
        if extracted:
            normal_obs.append(f"Extracted {len(extracted)} file-specific property field(s).")

    # Reference matrix from historical DB metadata records or baseline distribution
    ref_vectors = [
        _build_feature_vector(
            rec.get("file_size", 0),
            rec.get("extracted_metadata", {}),
            rec.get("exif_data", {}),
        )
        for rec in historical_records
    ]

    used_baseline = False
    if len(ref_vectors) < 5:
        used_baseline = True
        # Synthetic baseline representing typical normal evidence dimensions/sizes
        ref_vectors.extend(
            [
                [250000.0, 1920.0, 1080.0, 1.777, 12.0, 0.0, 0.0, 0.0],
                [420000.0, 1280.0, 720.0, 1.777, 8.0, 0.0, 0.0, 0.0],
                [1800000.0, 4032.0, 3024.0, 1.333, 24.0, 0.0, 0.0, 0.0],
                [950000.0, 2048.0, 1536.0, 1.333, 15.0, 0.0, 0.0, 0.0],
                [5200000.0, 1920.0, 1080.0, 1.777, 0.0, 0.0, 30.0, 30.0],
                [120000.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            ]
        )

    X_train = np.array(ref_vectors, dtype=np.float64)
    X_curr = np.array([current_vec], dtype=np.float64)

    clf = IsolationForest(contamination=0.1, random_state=42)
    clf.fit(X_train)
    pred = int(clf.predict(X_curr)[0])  # -1 = anomaly, 1 = normal
    score = float(clf.decision_function(X_curr)[0])
    is_anomaly = pred == -1

    if is_anomaly:
        unusual_obs.append(f"Isolation Forest flagged numerical metadata profile as an outlier (score={score:.4f}).")

    explanation = (
        f"Isolation Forest evaluated {len(current_vec)} numerical metadata features "
        f"against {len(ref_vectors)} reference sample(s)"
        f"{' (including baseline reference profiles due to limited historical records)' if used_baseline else ''}. "
        f"Decision score={score:.4f} ({'Anomalous outlier' if is_anomaly else 'Within expected range'}). "
        "Note: Missing or altered metadata alone does not prove digital tampering."
    )

    return {
        "algorithm": "IsolationForest",
        "is_anomaly": is_anomaly,
        "anomaly_score": round(score, 6),
        "normal_observations": normal_obs,
        "unusual_observations": unusual_obs,
        "explanation": explanation,
    }
