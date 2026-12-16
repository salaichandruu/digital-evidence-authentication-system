import os
import tempfile
import uuid
from pathlib import Path
import cv2
from django.conf import settings

from apps.evidence.crypto_service import resolve_safe_media_path
from .cnn_service import run_cnn_inference
from .ela_service import run_ela_on_image_bytes


def run_video_forensics(video_bytes: bytes, evidence_id: str, extension: str = "mp4", max_frames: int = 8) -> dict:
    """
    Extract keyframes, thumbnails, and video metadata using OpenCV.
    Applies ELA and CNN (if trained) to each extracted frame without modifying the original video.
    """
    out_dir = Path(settings.MEDIA_ROOT) / "video_frames" / evidence_id
    out_dir.mkdir(parents=True, exist_ok=True)

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=f".{extension}", delete=False) as tmp:
            tmp.write(video_bytes)
            tmp_path = tmp.name

        cap = cv2.VideoCapture(tmp_path)
        if not cap.isOpened():
            raise ValueError("Unable to open video stream with OpenCV.")

        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        fourcc_int = int(cap.get(cv2.CAP_PROP_FOURCC) or 0)
        codec = "".join([chr((fourcc_int >> 8 * i) & 0xFF) for i in range(4)]).strip("\x00")
        duration = round(frame_count / fps, 2) if fps > 0 and frame_count > 0 else 0.0

        frames_data = []
        if frame_count > 0:
            num_to_extract = min(max_frames, frame_count)
            indices = sorted(
                set(int(i * (frame_count - 1) / max(1, num_to_extract - 1)) for i in range(num_to_extract))
            )
            for idx in indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ret, frame = cap.read()
                if not ret or frame is None:
                    continue

                ok, buf = cv2.imencode(".png", frame)
                if not ok:
                    continue
                frame_bytes = buf.tobytes()

                uid = uuid.uuid4().hex[:8]
                frame_rel = f"video_frames/{evidence_id}/frame_{idx}_{uid}.png"
                thumb_rel = f"video_frames/{evidence_id}/thumb_{idx}_{uid}.png"
                resolve_safe_media_path(frame_rel).write_bytes(frame_bytes)

                # Generate thumbnail (320px wide)
                h, w = frame.shape[:2]
                thumb_w = 320
                thumb_h = max(1, int(h * (thumb_w / max(1, w))))
                thumb = cv2.resize(frame, (thumb_w, thumb_h), interpolation=cv2.INTER_AREA)
                ok_t, buf_t = cv2.imencode(".png", thumb)
                if ok_t:
                    resolve_safe_media_path(thumb_rel).write_bytes(buf_t.tobytes())

                ela_res = run_ela_on_image_bytes(frame_bytes, quality=90)
                cnn_res = run_cnn_inference(frame_bytes)
                ts = round(idx / fps, 2) if fps > 0 else 0.0

                frames_data.append(
                    {
                        "frame_number": idx,
                        "timestamp_seconds": ts,
                        "frame_image_path": frame_rel,
                        "thumbnail_path": thumb_rel,
                        "ela_image_path": ela_res["ela_image_path"],
                        "mean_ela_error": ela_res["mean_error"],
                        "cnn_label": cnn_res["prediction_label"],
                        "cnn_confidence": cnn_res["confidence_score"],
                    }
                )
        cap.release()

        summary = (
            f"Extracted {len(frames_data)} keyframe(s) from {frame_count} total frames "
            f"({width}x{height} @ {fps:.2f} FPS, duration {duration}s, codec '{codec or 'unknown'}')."
        )
        return {
            "duration_seconds": duration,
            "fps": round(fps, 2),
            "frame_count": frame_count,
            "width": width,
            "height": height,
            "codec": codec or "unknown",
            "extracted_frame_count": len(frames_data),
            "frames": frames_data,
            "summary": summary,
        }
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
