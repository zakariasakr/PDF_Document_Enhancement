"""Configuration objects for the PDF document enhancement pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from project_paths import get_reports_dir


DenoiseMethod = Literal["median", "gaussian", "bilateral", "none"]
ContrastMethod = Literal["histogram", "clahe", "none"]
SharpenMethod = Literal["laplacian", "unsharp", "none"]
ThresholdMethod = Literal["global", "adaptive", "none"]


@dataclass(slots=True)
class EnhancementConfig:
    """Runtime settings for all classical image processing stages."""

    dpi: int = 300
    image_format: str = "png"
    poppler_path: str | None = None

    deskew: bool = True
    min_skew_angle: float = 0.2
    max_skew_angle: float = 15.0
    border_crop: bool = True
    border_margin: int = 12

    denoise_method: DenoiseMethod = "median"
    median_kernel_size: int = 3
    gaussian_kernel_size: int = 5
    gaussian_sigma: float = 0.0
    bilateral_diameter: int = 9
    bilateral_sigma_color: float = 75.0
    bilateral_sigma_space: float = 75.0

    contrast_method: ContrastMethod = "clahe"
    clahe_clip_limit: float = 2.0
    clahe_tile_grid_size: tuple[int, int] = (8, 8)

    gamma: float = 1.0

    sharpen_method: SharpenMethod = "unsharp"
    laplacian_strength: float = 0.6
    unsharp_amount: float = 1.4
    unsharp_sigma: float = 1.0

    threshold_method: ThresholdMethod = "adaptive"
    global_threshold_value: int | None = None
    adaptive_block_size: int = 35
    adaptive_c: int = 11

    morphology_enabled: bool = True
    morphology_kernel_size: int = 2
    morphology_iterations: int = 1
    morphology_opening: bool = True
    morphology_closing: bool = True

    report_dir: Path = field(default_factory=get_reports_dir)


SUPPORTED_DENOISE_METHODS: tuple[DenoiseMethod, ...] = (
    "median",
    "gaussian",
    "bilateral",
    "none",
)
SUPPORTED_CONTRAST_METHODS: tuple[ContrastMethod, ...] = (
    "histogram",
    "clahe",
    "none",
)
SUPPORTED_SHARPEN_METHODS: tuple[SharpenMethod, ...] = (
    "laplacian",
    "unsharp",
    "none",
)
SUPPORTED_THRESHOLD_METHODS: tuple[ThresholdMethod, ...] = (
    "global",
    "adaptive",
    "none",
)
