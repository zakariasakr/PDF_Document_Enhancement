"""Image quality metrics for original and enhanced document pages."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from skimage.restoration import estimate_sigma

from enhancement.common import ensure_uint8_grayscale


@dataclass(slots=True, frozen=True)
class ImageQualityMetrics:
    """Quality scores for one image."""

    contrast: float
    sharpness: float
    noise: float


def read_grayscale_image(image_path: str | Path) -> np.ndarray:
    """Read an image as grayscale uint8."""

    path = Path(image_path)
    image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise RuntimeError(f"Could not load image for evaluation: {path}")
    return ensure_uint8_grayscale(image)


def contrast_score(image: np.ndarray) -> float:
    """Compute RMS contrast as the standard deviation of intensity values."""

    gray = ensure_uint8_grayscale(image)
    return float(np.std(gray))


def sharpness_score(image: np.ndarray) -> float:
    """Compute sharpness using variance of the Laplacian."""

    gray = ensure_uint8_grayscale(image)
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    return float(laplacian.var())


def noise_estimation(image: np.ndarray) -> float:
    """Estimate noise standard deviation using scikit-image's sigma estimator."""

    gray = ensure_uint8_grayscale(image).astype(np.float32) / 255.0
    try:
        sigma = estimate_sigma(gray, channel_axis=None, average_sigmas=True)
    except TypeError:
        sigma = estimate_sigma(gray, multichannel=False, average_sigmas=True)

    if isinstance(sigma, (list, tuple, np.ndarray)):
        sigma_value = float(np.mean(sigma))
    else:
        sigma_value = float(sigma)

    return sigma_value * 255.0


def compute_image_metrics(image: np.ndarray) -> ImageQualityMetrics:
    """Compute all supported image quality metrics for one image."""

    gray = ensure_uint8_grayscale(image)
    return ImageQualityMetrics(
        contrast=contrast_score(gray),
        sharpness=sharpness_score(gray),
        noise=noise_estimation(gray),
    )


def compute_image_file_metrics(image_path: str | Path) -> ImageQualityMetrics:
    """Compute all supported metrics for an image file."""

    return compute_image_metrics(read_grayscale_image(image_path))


def percent_change(before: float, after: float) -> float:
    """Return percentage change from before to after."""

    denominator = abs(before) if abs(before) > 1e-9 else 1.0
    return ((after - before) / denominator) * 100.0


def compare_quality(
    original_path: str | Path,
    enhanced_path: str | Path,
) -> dict[str, float]:
    """Compute before/after metrics for one page."""

    original = compute_image_file_metrics(original_path)
    enhanced = compute_image_file_metrics(enhanced_path)

    return {
        "contrast_original": original.contrast,
        "contrast_enhanced": enhanced.contrast,
        "contrast_improvement": enhanced.contrast - original.contrast,
        "contrast_improvement_percent": percent_change(
            original.contrast,
            enhanced.contrast,
        ),
        "sharpness_original": original.sharpness,
        "sharpness_enhanced": enhanced.sharpness,
        "sharpness_change_percent": percent_change(
            original.sharpness,
            enhanced.sharpness,
        ),
        "noise_original": original.noise,
        "noise_enhanced": enhanced.noise,
        "noise_change_percent": percent_change(original.noise, enhanced.noise),
    }
