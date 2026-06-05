"""Global and adaptive thresholding for document binarization."""

from __future__ import annotations

import cv2
import numpy as np

from config import EnhancementConfig
from enhancement.common import ensure_uint8_grayscale, make_odd


def global_threshold(
    image: np.ndarray,
    threshold_value: int | None = None,
) -> np.ndarray:
    """Binarize with a global threshold; Otsu's method is used when value is None."""

    gray = ensure_uint8_grayscale(image)
    if threshold_value is None:
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        return binary

    value = int(np.clip(threshold_value, 0, 255))
    _, binary = cv2.threshold(gray, value, 255, cv2.THRESH_BINARY)
    return binary


def adaptive_threshold(
    image: np.ndarray,
    block_size: int = 35,
    c_value: int = 11,
) -> np.ndarray:
    """Binarize with adaptive Gaussian thresholding."""

    gray = ensure_uint8_grayscale(image)
    block_size = make_odd(block_size, minimum=3)
    return cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        block_size,
        int(c_value),
    )


def apply_threshold(image: np.ndarray, config: EnhancementConfig) -> np.ndarray:
    """Apply the selected thresholding method."""

    if config.threshold_method == "global":
        return global_threshold(image, config.global_threshold_value)
    if config.threshold_method == "adaptive":
        return adaptive_threshold(
            image,
            config.adaptive_block_size,
            config.adaptive_c,
        )
    if config.threshold_method == "none":
        return ensure_uint8_grayscale(image)

    raise ValueError(f"Unsupported threshold method: {config.threshold_method}")
