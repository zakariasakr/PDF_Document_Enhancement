"""End-to-end page enhancement pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from config import EnhancementConfig
from enhancement.denoise import apply_denoise
from enhancement.gamma import gamma_correction
from enhancement.histogram import apply_contrast
from enhancement.morphology import apply_morphology
from enhancement.preprocess import preprocess_page
from enhancement.sharpen import apply_sharpen
from enhancement.threshold import apply_threshold


@dataclass(slots=True, frozen=True)
class PageProcessingResult:
    """Metadata for one processed page."""

    page_number: int
    original_path: Path
    enhanced_path: Path
    skew_angle: float
    cropped: bool


def load_page_image(image_path: str | Path) -> np.ndarray:
    """Load a page image with OpenCV."""

    path = Path(image_path)
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        raise RuntimeError(f"Could not load page image: {path}")
    return image


def enhance_image(
    image: np.ndarray,
    config: EnhancementConfig,
) -> tuple[np.ndarray, dict[str, float | bool]]:
    """Run all configured classical image processing stages on one page image."""

    preprocessed = preprocess_page(
        image,
        deskew_enabled=config.deskew,
        border_crop_enabled=config.border_crop,
        min_skew_angle=config.min_skew_angle,
        max_skew_angle=config.max_skew_angle,
        border_margin=config.border_margin,
    )

    result = apply_denoise(preprocessed.image, config)
    result = apply_contrast(result, config)
    result = gamma_correction(result, config.gamma)
    result = apply_sharpen(result, config)
    result = apply_threshold(result, config)

    if config.threshold_method != "none" and config.morphology_enabled:
        result = apply_morphology(result, config)

    metadata: dict[str, float | bool] = {
        "skew_angle": preprocessed.skew_angle,
        "cropped": preprocessed.cropped,
    }
    return result, metadata


def save_page_image(image: np.ndarray, output_path: str | Path) -> Path:
    """Save an enhanced page image and verify that OpenCV wrote it successfully."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    success = cv2.imwrite(str(path), image)
    if not success:
        raise RuntimeError(f"Could not write enhanced page image: {path}")
    return path


def enhance_page(
    image_path: str | Path,
    output_path: str | Path,
    page_number: int,
    config: EnhancementConfig,
) -> PageProcessingResult:
    """Enhance a single rendered PDF page and save the processed image."""

    original_path = Path(image_path)
    image = load_page_image(original_path)
    enhanced_image, metadata = enhance_image(image, config)
    enhanced_path = save_page_image(enhanced_image, output_path)

    return PageProcessingResult(
        page_number=page_number,
        original_path=original_path,
        enhanced_path=enhanced_path,
        skew_angle=float(metadata["skew_angle"]),
        cropped=bool(metadata["cropped"]),
    )
