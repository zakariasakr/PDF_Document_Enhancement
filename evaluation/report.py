"""Generate visual and tabular reports for document enhancement."""

from __future__ import annotations

import csv
from dataclasses import asdict
from pathlib import Path
from typing import Any, Iterable

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

from config import EnhancementConfig
from enhancement.histogram import compare_contrast_methods
from evaluation.metrics import contrast_score, read_grayscale_image


def _read_for_plot(image_path: str | Path) -> np.ndarray:
    image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise RuntimeError(f"Could not read image for report: {image_path}")
    return image


def _plot_histogram(axis: Any, image: np.ndarray, title: str, color: str) -> None:
    axis.hist(image.ravel(), bins=256, range=(0, 255), color=color, alpha=0.85)
    axis.set_title(title)
    axis.set_xlim(0, 255)
    axis.set_xlabel("Intensity")
    axis.set_ylabel("Pixels")


def create_page_visual_report(
    original_path: str | Path,
    enhanced_path: str | Path,
    output_path: str | Path,
    page_number: int,
) -> Path:
    """Create a side-by-side original/enhanced image and histogram report."""

    original = _read_for_plot(original_path)
    enhanced = _read_for_plot(enhanced_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    figure, axes = plt.subplots(2, 2, figsize=(12, 9))
    figure.suptitle(f"Page {page_number:03d}: Original vs Enhanced", fontsize=14)

    axes[0, 0].imshow(original, cmap="gray")
    axes[0, 0].set_title("Original Page")
    axes[0, 0].axis("off")

    axes[0, 1].imshow(enhanced, cmap="gray")
    axes[0, 1].set_title("Enhanced Page")
    axes[0, 1].axis("off")

    _plot_histogram(axes[1, 0], original, "Original Histogram", "#1f77b4")
    _plot_histogram(axes[1, 1], enhanced, "Enhanced Histogram", "#2ca02c")

    figure.tight_layout(rect=(0, 0, 1, 0.96))
    figure.savefig(output_path, dpi=160)
    plt.close(figure)
    return output_path


def create_contrast_methods_report(
    original_path: str | Path,
    output_path: str | Path,
    page_number: int,
) -> Path:
    """Compare original, histogram equalization, and CLAHE outputs."""

    original = read_grayscale_image(original_path)
    comparison_images = compare_contrast_methods(original)
    titles = {
        "original": "Original",
        "histogram_equalization": "Histogram Equalization",
        "clahe": "CLAHE",
    }

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    figure, axes = plt.subplots(2, 3, figsize=(15, 8))
    figure.suptitle(
        f"Page {page_number:03d}: Contrast Enhancement Comparison",
        fontsize=14,
    )

    for column, (name, image) in enumerate(comparison_images.items()):
        score = contrast_score(image)
        axes[0, column].imshow(image, cmap="gray")
        axes[0, column].set_title(f"{titles[name]}\nContrast: {score:.2f}")
        axes[0, column].axis("off")
        _plot_histogram(
            axes[1, column],
            image,
            f"{titles[name]} Histogram",
            ["#4c78a8", "#f58518", "#54a24b"][column],
        )

    figure.tight_layout(rect=(0, 0, 1, 0.95))
    figure.savefig(output_path, dpi=160)
    plt.close(figure)
    return output_path


def create_comparison_pdf(
    page_pairs: Iterable[tuple[int, Path, Path]],
    output_pdf: str | Path,
) -> Path:
    """Create a multi-page PDF report with original/enhanced pages and histograms."""

    output_pdf = Path(output_pdf)
    output_pdf.parent.mkdir(parents=True, exist_ok=True)

    with PdfPages(output_pdf) as pdf:
        for page_number, original_path, enhanced_path in page_pairs:
            original = _read_for_plot(original_path)
            enhanced = _read_for_plot(enhanced_path)

            figure, axes = plt.subplots(2, 2, figsize=(12, 9))
            figure.suptitle(
                f"Page {page_number:03d}: Original PDF vs Enhanced PDF",
                fontsize=14,
            )
            axes[0, 0].imshow(original, cmap="gray")
            axes[0, 0].set_title("Original Page")
            axes[0, 0].axis("off")

            axes[0, 1].imshow(enhanced, cmap="gray")
            axes[0, 1].set_title("Enhanced Page")
            axes[0, 1].axis("off")

            _plot_histogram(axes[1, 0], original, "Original Histogram", "#1f77b4")
            _plot_histogram(axes[1, 1], enhanced, "Enhanced Histogram", "#2ca02c")

            figure.tight_layout(rect=(0, 0, 1, 0.96))
            pdf.savefig(figure)
            plt.close(figure)

    return output_pdf


def write_metrics_csv(
    page_results: list[dict[str, Any]],
    output_path: str | Path,
) -> Path:
    """Write per-page metrics to a CSV file."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not page_results:
        output_path.write_text("", encoding="utf-8")
        return output_path

    fieldnames: list[str] = []
    for result in page_results:
        for key in result:
            if key not in fieldnames:
                fieldnames.append(key)

    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(page_results)

    return output_path


def _format_number(value: Any) -> str:
    if value is None:
        return "N/A"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (int, float)):
        return f"{value:.2f}"
    return str(value)


def write_markdown_report(
    page_results: list[dict[str, Any]],
    config: EnhancementConfig,
    output_path: str | Path,
    enhanced_pdf: str | Path,
    original_pdf: str | Path,
    comparison_pdf: str | Path | None = None,
) -> Path:
    """Write a readable Markdown report for the full enhancement run."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    config_values = asdict(config)
    config_values["report_dir"] = str(config.report_dir)

    lines = [
        "# PDF Document Enhancement Report",
        "",
        f"- Original PDF: `{Path(original_pdf)}`",
        f"- Enhanced PDF: `{Path(enhanced_pdf)}`",
    ]
    if comparison_pdf is not None:
        lines.append(f"- Comparison PDF: `{Path(comparison_pdf)}`")

    lines.extend(
        [
            "",
            "## Processing Configuration",
            "",
            "| Setting | Value |",
            "|---|---|",
        ]
    )
    for key, value in config_values.items():
        lines.append(f"| {key} | `{value}` |")

    lines.extend(
        [
            "",
            "## Per-Page Metrics",
            "",
            "| Page | Skew Angle | Cropped | Contrast Before | Contrast After | Contrast Improvement % | Sharpness Before | Sharpness After | Noise Before | Noise After | OCR Conf. Before | OCR Conf. After |",
            "|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )

    for result in page_results:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(result.get("page")),
                    _format_number(result.get("skew_angle")),
                    _format_number(result.get("cropped")),
                    _format_number(result.get("contrast_original")),
                    _format_number(result.get("contrast_enhanced")),
                    _format_number(result.get("contrast_improvement_percent")),
                    _format_number(result.get("sharpness_original")),
                    _format_number(result.get("sharpness_enhanced")),
                    _format_number(result.get("noise_original")),
                    _format_number(result.get("noise_enhanced")),
                    _format_number(result.get("ocr_confidence_original")),
                    _format_number(result.get("ocr_confidence_enhanced")),
                ]
            )
            + " |"
        )

    lines.extend(["", "## Visual Reports", ""])
    for result in page_results:
        visual_path = result.get("visual_report")
        contrast_path = result.get("contrast_report")
        if visual_path:
            lines.append(f"- Page {result.get('page')}: `{visual_path}`")
        if contrast_path:
            lines.append(f"- Page {result.get('page')} contrast comparison: `{contrast_path}`")

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output_path
