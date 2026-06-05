"""Preprocessing utilities: grayscale conversion, deskewing, and border crop."""

from __future__ import annotations

import logging
from dataclasses import dataclass

import cv2
import numpy as np

from enhancement.common import ensure_uint8_grayscale

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True, frozen=True)
class PreprocessResult:
    """Result of preprocessing a page image."""

    image: np.ndarray
    skew_angle: float
    cropped: bool


def to_grayscale(image: np.ndarray) -> np.ndarray:
    """Convert an OpenCV image to grayscale uint8."""

    return ensure_uint8_grayscale(image)


def detect_skew_angle(gray_image: np.ndarray) -> float:
    """Estimate document skew angle in degrees using foreground pixels."""

    gray = ensure_uint8_grayscale(gray_image)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    _, binary = cv2.threshold(
        blurred, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU
    )

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
    coords = cv2.findNonZero(binary)

    if coords is None or len(coords) < 100:
        return 0.0

    angle = cv2.minAreaRect(coords)[-1]
    if angle < -45:
        normalized_angle = 90 + angle
    elif angle > 45:
        normalized_angle = angle - 90
    else:
        normalized_angle = angle

    correction_angle = -normalized_angle

    if abs(correction_angle) > 45:
        return 0.0

    return float(correction_angle)


def rotate_image(
    gray_image: np.ndarray,
    angle: float,
    border_value: int = 255,
) -> np.ndarray:
    """Rotate an image around its center while keeping the original canvas size."""

    gray = ensure_uint8_grayscale(gray_image)
    height, width = gray.shape[:2]
    center = (width // 2, height // 2)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(
        gray,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=border_value,
    )


def deskew(
    gray_image: np.ndarray,
    min_angle: float = 0.2,
    max_angle: float = 15.0,
) -> tuple[np.ndarray, float]:
    """Deskew a page if the estimated correction angle is within a safe range."""

    angle = detect_skew_angle(gray_image)
    if abs(angle) < min_angle or abs(angle) > max_angle:
        return ensure_uint8_grayscale(gray_image), 0.0

    LOGGER.debug("Deskewing page by %.3f degrees.", angle)
    return rotate_image(gray_image, angle), angle


def crop_borders(
    gray_image: np.ndarray,
    margin: int = 12,
    dark_threshold: int = 245,
    min_width_ratio: float = 0.25,
    min_height_ratio: float = 0.25,
) -> tuple[np.ndarray, bool]:
    """Crop mostly blank outer margins while keeping a safety margin."""

    gray = ensure_uint8_grayscale(gray_image)
    height, width = gray.shape[:2]
    mask = (gray < dark_threshold).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    coords = cv2.findNonZero(mask)
    if coords is None:
        return gray, False

    x, y, crop_width, crop_height = cv2.boundingRect(coords)
    if crop_width < width * min_width_ratio or crop_height < height * min_height_ratio:
        return gray, False

    left = max(x - margin, 0)
    top = max(y - margin, 0)
    right = min(x + crop_width + margin, width)
    bottom = min(y + crop_height + margin, height)

    if left == 0 and top == 0 and right == width and bottom == height:
        return gray, False

    return gray[top:bottom, left:right], True


def preprocess_page(
    image: np.ndarray,
    deskew_enabled: bool = True,
    border_crop_enabled: bool = True,
    min_skew_angle: float = 0.2,
    max_skew_angle: float = 15.0,
    border_margin: int = 12,
) -> PreprocessResult:
    """Run grayscale conversion, optional deskewing, and optional border crop."""

    gray = to_grayscale(image)
    skew_angle = 0.0
    cropped = False

    if deskew_enabled:
        gray, skew_angle = deskew(gray, min_skew_angle, max_skew_angle)

    if border_crop_enabled:
        gray, cropped = crop_borders(gray, margin=border_margin)

    return PreprocessResult(image=gray, skew_angle=skew_angle, cropped=cropped)
