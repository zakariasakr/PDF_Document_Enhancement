"""Histogram-based contrast enhancement methods."""

from __future__ import annotations

import cv2
import numpy as np

from config import EnhancementConfig
from enhancement.common import ensure_uint8_grayscale


def histogram_equalization(image: np.ndarray) -> np.ndarray:
    """Enhance global contrast using histogram equalization."""

    gray = ensure_uint8_grayscale(image)
    return cv2.equalizeHist(gray)


def clahe_enhancement(
    image: np.ndarray,
    clip_limit: float = 2.0,
    tile_grid_size: tuple[int, int] = (8, 8),
) -> np.ndarray:
    """Enhance local contrast using Contrast Limited Adaptive Histogram Equalization."""

    gray = ensure_uint8_grayscale(image)
    clahe = cv2.createCLAHE(
        clipLimit=max(float(clip_limit), 0.1),
        tileGridSize=tile_grid_size,
    )
    return clahe.apply(gray)


def compare_contrast_methods(image: np.ndarray) -> dict[str, np.ndarray]:
    """Return images enhanced by the supported contrast enhancement methods."""

    gray = ensure_uint8_grayscale(image)
    return {
        "original": gray,
        "histogram_equalization": histogram_equalization(gray),
        "clahe": clahe_enhancement(gray),
    }


def apply_contrast(image: np.ndarray, config: EnhancementConfig) -> np.ndarray:
    """Apply the selected contrast enhancement method."""

    if config.contrast_method == "histogram":
        return histogram_equalization(image)
    if config.contrast_method == "clahe":
        return clahe_enhancement(
            image,
            config.clahe_clip_limit,
            config.clahe_tile_grid_size,
        )
    if config.contrast_method == "none":
        return ensure_uint8_grayscale(image)

    raise ValueError(f"Unsupported contrast method: {config.contrast_method}")
