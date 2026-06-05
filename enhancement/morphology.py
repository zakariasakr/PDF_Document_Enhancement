"""Morphological opening and closing for post-threshold text cleanup."""

from __future__ import annotations

import cv2
import numpy as np

from config import EnhancementConfig
from enhancement.common import ensure_uint8_grayscale, make_kernel


def opening(
    image: np.ndarray,
    kernel_size: int = 2,
    iterations: int = 1,
) -> np.ndarray:
    """Remove isolated foreground noise using morphological opening."""

    gray = ensure_uint8_grayscale(image)
    return cv2.morphologyEx(
        gray,
        cv2.MORPH_OPEN,
        make_kernel(kernel_size),
        iterations=max(int(iterations), 1),
    )


def closing(
    image: np.ndarray,
    kernel_size: int = 2,
    iterations: int = 1,
) -> np.ndarray:
    """Fill small text gaps using morphological closing."""

    gray = ensure_uint8_grayscale(image)
    return cv2.morphologyEx(
        gray,
        cv2.MORPH_CLOSE,
        make_kernel(kernel_size),
        iterations=max(int(iterations), 1),
    )


def apply_morphology(image: np.ndarray, config: EnhancementConfig) -> np.ndarray:
    """Apply opening and closing according to configuration."""

    result = ensure_uint8_grayscale(image)
    if not config.morphology_enabled:
        return result

    if config.morphology_opening:
        result = opening(
            result,
            config.morphology_kernel_size,
            config.morphology_iterations,
        )

    if config.morphology_closing:
        result = closing(
            result,
            config.morphology_kernel_size,
            config.morphology_iterations,
        )

    return result
