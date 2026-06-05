"""Classical sharpening operators for document pages."""

from __future__ import annotations

import cv2
import numpy as np

from config import EnhancementConfig
from enhancement.common import ensure_uint8_grayscale


def laplacian_sharpening(
    image: np.ndarray,
    strength: float = 0.6,
) -> np.ndarray:
    """Sharpen using the Laplacian second derivative operator."""

    gray = ensure_uint8_grayscale(image)
    laplacian = cv2.Laplacian(gray.astype(np.float32), cv2.CV_32F, ksize=3)
    sharpened = gray.astype(np.float32) - float(strength) * laplacian
    return np.clip(sharpened, 0, 255).astype(np.uint8)


def unsharp_masking(
    image: np.ndarray,
    amount: float = 1.4,
    sigma: float = 1.0,
) -> np.ndarray:
    """Sharpen by subtracting a Gaussian-blurred version of the page."""

    gray = ensure_uint8_grayscale(image)
    blurred = cv2.GaussianBlur(gray, (0, 0), sigmaX=max(float(sigma), 0.1))
    sharpened = cv2.addWeighted(gray, 1.0 + float(amount), blurred, -float(amount), 0)
    return np.clip(sharpened, 0, 255).astype(np.uint8)


def apply_sharpen(image: np.ndarray, config: EnhancementConfig) -> np.ndarray:
    """Apply the selected sharpening method."""

    if config.sharpen_method == "laplacian":
        return laplacian_sharpening(image, config.laplacian_strength)
    if config.sharpen_method == "unsharp":
        return unsharp_masking(image, config.unsharp_amount, config.unsharp_sigma)
    if config.sharpen_method == "none":
        return ensure_uint8_grayscale(image)

    raise ValueError(f"Unsupported sharpening method: {config.sharpen_method}")
