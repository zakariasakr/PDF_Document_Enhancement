"""Shared helpers for enhancement modules."""

from __future__ import annotations

import cv2
import numpy as np


def ensure_uint8_grayscale(image: np.ndarray) -> np.ndarray:
    """Return a single-channel uint8 image suitable for OpenCV operations."""

    if image is None:
        raise ValueError("Image is empty.")

    if image.ndim == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    if image.ndim != 2:
        raise ValueError(f"Expected a grayscale image, got shape {image.shape}.")

    if image.dtype == np.uint8:
        return image

    return np.clip(image, 0, 255).astype(np.uint8)


def make_odd(value: int, minimum: int = 3) -> int:
    """Return an odd integer greater than or equal to minimum."""

    value = max(int(value), minimum)
    return value if value % 2 == 1 else value + 1


def make_kernel(size: int) -> np.ndarray:
    """Create a square morphology kernel."""

    size = max(int(size), 1)
    return np.ones((size, size), dtype=np.uint8)
