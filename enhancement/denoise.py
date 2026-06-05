"""Noise removal filters for scanned document images."""

from __future__ import annotations

import cv2
import numpy as np

from config import EnhancementConfig
from enhancement.common import ensure_uint8_grayscale, make_odd


def median_filter(image: np.ndarray, kernel_size: int = 3) -> np.ndarray:
    """Remove salt-and-pepper noise using a median filter."""

    gray = ensure_uint8_grayscale(image)
    return cv2.medianBlur(gray, make_odd(kernel_size))


def gaussian_filter(
    image: np.ndarray,
    kernel_size: int = 5,
    sigma: float = 0.0,
) -> np.ndarray:
    """Smooth Gaussian noise using a Gaussian low-pass filter."""

    gray = ensure_uint8_grayscale(image)
    kernel = make_odd(kernel_size)
    return cv2.GaussianBlur(gray, (kernel, kernel), sigmaX=sigma)


def bilateral_filter(
    image: np.ndarray,
    diameter: int = 9,
    sigma_color: float = 75.0,
    sigma_space: float = 75.0,
) -> np.ndarray:
    """Reduce noise while preserving edges using bilateral filtering."""

    gray = ensure_uint8_grayscale(image)
    diameter = max(int(diameter), 1)
    return cv2.bilateralFilter(gray, diameter, sigma_color, sigma_space)


def apply_denoise(image: np.ndarray, config: EnhancementConfig) -> np.ndarray:
    """Apply the selected denoising method."""

    if config.denoise_method == "median":
        return median_filter(image, config.median_kernel_size)
    if config.denoise_method == "gaussian":
        return gaussian_filter(
            image,
            config.gaussian_kernel_size,
            config.gaussian_sigma,
        )
    if config.denoise_method == "bilateral":
        return bilateral_filter(
            image,
            config.bilateral_diameter,
            config.bilateral_sigma_color,
            config.bilateral_sigma_space,
        )
    if config.denoise_method == "none":
        return ensure_uint8_grayscale(image)

    raise ValueError(f"Unsupported denoise method: {config.denoise_method}")
