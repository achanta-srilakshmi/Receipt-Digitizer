from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from app.core.config import settings


def _detect_skew_angle(denoised_image: np.ndarray) -> float:
    edges = cv2.Canny(denoised_image, 50, 150, apertureSize=3)
    lines = cv2.HoughLines(edges, 1, np.pi / 180, 120)
    if lines is None or len(lines) == 0:
        return 0.0

    angles = []
    for line in lines:
        rho, theta = line[0]
        _ = rho
        angle_deg = (theta * 180.0 / np.pi) - 90.0
        if -45.0 <= angle_deg <= 45.0:
            angles.append(angle_deg)

    if not angles:
        return 0.0
    return float(np.median(angles))


async def enhance_image(image_path: str) -> str:
    try:
        source_path = Path(image_path)
        if not source_path.exists():
            raise ValueError(f"Image not found: {image_path}")

        # 1. Read image
        img = cv2.imread(str(source_path))
        if img is None:
            raise ValueError("Failed to read image")

        # 2. Grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 3. Denoise
        denoised = cv2.fastNlMeansDenoising(gray, h=10)

        # 4. Deskew using HoughLines on Canny edges, then warpAffine rotation
        angle = _detect_skew_angle(denoised)
        height, width = denoised.shape[:2]
        center = (width / 2.0, height / 2.0)
        rotate_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        deskewed = cv2.warpAffine(
            denoised,
            rotate_matrix,
            (width, height),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )

        # 5. Sharpen
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
        sharpened = cv2.filter2D(deskewed, -1, kernel)

        # 6. CLAHE contrast enhancement
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        final = clahe.apply(sharpened)

        # 7. Save to UPLOAD_DIR with _enhanced.jpg suffix
        upload_dir = Path(getattr(settings, "UPLOAD_DIR", "uploads"))
        upload_dir.mkdir(parents=True, exist_ok=True)
        output_filename = f"{source_path.stem}_enhanced.jpg"
        output_path = upload_dir / output_filename

        success = cv2.imwrite(str(output_path), final)
        if not success:
            raise ValueError("Failed to write enhanced image")

        return str(output_path)
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"Image enhancement failed: {exc}") from exc
