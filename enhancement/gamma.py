"""Brightness correction using gamma transformation."""

from __future__ import annotations

import cv2
import numpy as np

from enhancement.common import ensure_uint8_grayscale


def gamma_correction(image: np.ndarray, gamma: float = 1.0) -> np.ndarray:
    """Apply gamma correction with a lookup table.

    Values greater than 1.0 brighten the page; values between 0 and 1 darken it.
    """

    if gamma <= 0:
        raise ValueError("Gamma must be greater than zero.")

    gray = ensure_uint8_grayscale(image)
    inv_gamma = 1.0 / gamma
    table = np.array(
        [((value / 255.0) ** inv_gamma) * 255 for value in range(256)],
        dtype=np.uint8,
    )
    return cv2.LUT(gray, table)
