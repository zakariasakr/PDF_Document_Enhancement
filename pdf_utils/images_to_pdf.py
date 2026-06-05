"""Build a PDF document from enhanced page images."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Iterable

import img2pdf
from PIL import Image

from project_paths import get_temp_dir


def _normalize_image_for_pdf(image_path: Path, temp_dir: Path) -> Path:
    """Convert images with alpha/palette modes to RGB files acceptable to img2pdf."""

    with Image.open(image_path) as image:
        if image.mode in {"1", "L", "RGB"}:
            return image_path

        rgb_image = image.convert("RGB")
        normalized_path = temp_dir / f"{image_path.stem}_rgb.png"
        rgb_image.save(normalized_path)
        return normalized_path


def images_to_pdf(
    image_paths: Iterable[str | Path],
    output_pdf: str | Path,
    dpi: int = 300,
) -> Path:
    """Combine image files into a single PDF document."""

    paths = [Path(path) for path in image_paths]
    if not paths:
        raise ValueError("No images were provided for PDF reconstruction.")

    for path in paths:
        if not path.exists():
            raise FileNotFoundError(f"Page image does not exist: {path}")

    output_pdf = Path(output_pdf)
    output_pdf.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        prefix="enhanced_pdf_",
        dir=get_temp_dir(),
    ) as temp_name:
        temp_dir = Path(temp_name)
        normalized_paths = [
            _normalize_image_for_pdf(path, temp_dir) for path in paths
        ]
        layout_fun = img2pdf.get_fixed_dpi_layout_fun((int(dpi), int(dpi)))
        pdf_bytes = img2pdf.convert(
            [str(path) for path in normalized_paths],
            layout_fun=layout_fun,
        )
        output_pdf.write_bytes(pdf_bytes)

    return output_pdf
