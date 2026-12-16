import io
import uuid
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops
from django.conf import settings

from apps.evidence.crypto_service import resolve_safe_media_path


def run_ela_on_image_bytes(image_bytes: bytes, quality: int = 90) -> dict:
    """
    Perform Error Level Analysis (ELA) on raw image bytes in memory.
    Saves the generated ELA visualization PNG under MEDIA_ROOT/ela_outputs/.
    """
    with Image.open(io.BytesIO(image_bytes)) as img:
        original = img.convert("RGB")
        width, height = original.size

        buffer = io.BytesIO()
        original.save(buffer, "JPEG", quality=quality)
        buffer.seek(0)

        with Image.open(buffer) as recompressed:
            diff = ImageChops.difference(original, recompressed.convert("RGB"))

        diff_arr = np.asarray(diff, dtype=np.float32)
        mean_error = float(np.mean(diff_arr))
        max_error = float(np.max(diff_arr))
        std_error = float(np.std(diff_arr))

        # Amplify difference for forensic visualization
        scale = (255.0 / max_error) if max_error > 0 else 1.0
        scale = min(scale, 20.0)
        amplified_arr = np.clip(diff_arr * scale, 0, 255).astype(np.uint8)
        ela_img = Image.fromarray(amplified_arr, mode="RGB")

        out_dir = Path(settings.MEDIA_ROOT) / "ela_outputs"
        out_dir.mkdir(parents=True, exist_ok=True)
        rel_path = f"ela_outputs/ela_{uuid.uuid4().hex}.png"
        abs_path = resolve_safe_media_path(rel_path)
        ela_img.save(abs_path, format="PNG")

        # 4x4 grid scan for high-variance regions
        gray_err = np.mean(diff_arr, axis=2)
        threshold = mean_error + 1.5 * std_error
        high_variance_regions = []
        grid_rows, grid_cols = 4, 4
        cell_h = max(1, height // grid_rows)
        cell_w = max(1, width // grid_cols)

        for r in range(grid_rows):
            for c in range(grid_cols):
                y1, y2 = r * cell_h, (height if r == grid_rows - 1 else (r + 1) * cell_h)
                x1, x2 = c * cell_w, (width if c == grid_cols - 1 else (c + 1) * cell_w)
                region_mean = float(np.mean(gray_err[y1:y2, x1:x2]))
                if region_mean > threshold and region_mean > 1.0:
                    high_variance_regions.append(
                        {
                            "region": f"R{r+1}C{c+1}",
                            "x": int(x1),
                            "y": int(y1),
                            "width": int(x2 - x1),
                            "height": int(y2 - y1),
                            "mean_error": round(region_mean, 3),
                        }
                    )

        if high_variance_regions:
            observations = (
                f"ELA (Q={quality}) detected {len(high_variance_regions)} region(s) with elevated "
                f"compression error variance above threshold ({threshold:.2f}). "
                f"Overall mean error={mean_error:.2f}, max={max_error:.2f}. "
                "Investigator should visually inspect highlighted grid regions; elevated ELA does not alone prove tampering."
            )
        else:
            observations = (
                f"ELA (Q={quality}) shows relatively uniform compression error distribution "
                f"(mean={mean_error:.2f}, std={std_error:.2f}, max={max_error:.2f}). "
                "No localized high-variance compression anomalies exceeded the statistical threshold."
            )

        return {
            "ela_image_path": rel_path,
            "quality_level": quality,
            "mean_error": round(mean_error, 4),
            "max_error": round(max_error, 4),
            "std_error": round(std_error, 4),
            "high_variance_regions": high_variance_regions,
            "observations": observations,
        }
