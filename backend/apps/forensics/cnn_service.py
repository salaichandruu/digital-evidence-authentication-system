import io
import json
import logging
import os
import threading
from pathlib import Path
import numpy as np
from PIL import Image
from django.conf import settings

logger = logging.getLogger(__name__)

_MODEL_LOCK = threading.Lock()
_CACHED_MODEL = None
_CACHED_VERSION = None
_CACHED_MTIME = None


def get_cnn_model_info() -> tuple[bool, str]:
    model_path = Path(settings.CNN_MODEL_PATH)
    if not model_path.exists():
        return False, "unavailable"
    meta_path = model_path.parent / "model_metadata.json"
    version = "v1.0"
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            version = meta.get("version", "v1.0")
        except Exception:
            pass
    return True, version


def _load_cnn_model():
    global _CACHED_MODEL, _CACHED_VERSION, _CACHED_MTIME
    model_path = Path(settings.CNN_MODEL_PATH)
    available, version = get_cnn_model_info()
    if not available:
        return None, "unavailable"

    mtime = model_path.stat().st_mtime
    with _MODEL_LOCK:
        if _CACHED_MODEL is None or _CACHED_MTIME != mtime:
            os.environ.setdefault("KERAS_HOME", str(Path(settings.BASE_DIR) / ".keras"))
            import tensorflow as tf
            _CACHED_MODEL = tf.keras.models.load_model(str(model_path))
            _CACHED_VERSION = version
            _CACHED_MTIME = mtime
    return _CACHED_MODEL, _CACHED_VERSION or version


def preload_cnn_model() -> bool:
    """Automatically load trained CNN weights into memory when Django starts."""
    try:
        model, version = _load_cnn_model()
        if model is not None:
            logger.info("Loaded CNN tampering detection model (%s) from %s", version, settings.CNN_MODEL_PATH)
            return True
        logger.warning("CNN model weights not found at %s; CNN inference unavailable.", settings.CNN_MODEL_PATH)
        return False
    except Exception as exc:
        logger.exception("Failed to preload CNN model from %s: %s", settings.CNN_MODEL_PATH, exc)
        return False


def run_cnn_inference(image_bytes: bytes) -> dict:
    """
    Run CNN tampering classification if a trained model exists on disk.
    If no trained model exists, returns MODEL_NOT_TRAINED honestly without fabricating predictions.
    """
    model, version = _load_cnn_model()
    if model is None:
        return {
            "model_status": "MODEL_NOT_TRAINED",
            "model_version": "unavailable",
            "prediction_label": "MODEL_NOT_TRAINED",
            "confidence_score": None,
            "raw_score": None,
            "disclaimer": (
                "CNN model weights were not found at the configured path. "
                "Train the model using backend/ai_models/train_cnn.py with a labelled dataset. "
                "ELA and pHash forensic results remain independently available."
            ),
        }

    # The trained .keras model includes a Rescaling(1./255) layer, so pass [0, 255] RGB float32 values.
    with Image.open(io.BytesIO(image_bytes)) as img:
        resized = img.convert("RGB").resize((128, 128))
        arr = np.asarray(resized, dtype=np.float32)
        batch = np.expand_dims(arr, axis=0)

    preds = model.predict(batch, verbose=0)
    raw_score = float(preds[0][0]) if preds.shape[-1] == 1 else float(preds[0][1])
    if raw_score >= 0.5:
        label = "POTENTIALLY_MANIPULATED"
        confidence = round(raw_score * 100.0, 2)
    else:
        label = "AUTHENTIC"
        confidence = round((1.0 - raw_score) * 100.0, 2)

    return {
        "model_status": "TRAINED",
        "model_version": version,
        "prediction_label": label,
        "confidence_score": confidence,
        "raw_score": round(raw_score, 6),
        "disclaimer": (
            "CNN inference is a probabilistic pattern indicator trained on forensic image datasets. "
            "It does not independently prove an image is authentic or fake."
        ),
    }
