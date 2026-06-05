"""Convert PDF pages to image files."""

from __future__ import annotations

import logging
from pathlib import Path

from pdf2image import convert_from_path
from pdf2image.exceptions import (
    PDFInfoNotInstalledError,
    PDFPageCountError,
    PDFSyntaxError,
)

from project_paths import get_poppler_path, is_valid_poppler_path

LOGGER = logging.getLogger(__name__)


def convert_pdf_to_images(
    pdf_path: str | Path,
    output_dir: str | Path,
    dpi: int = 300,
    fmt: str = "png",
    poppler_path: str | None = None,
) -> list[Path]:
    """Convert every page in a PDF into an image file.

    Args:
        pdf_path: Input PDF document.
        output_dir: Directory where rendered pages are stored.
        dpi: Rendering resolution.
        fmt: Output image format supported by Pillow/pdf2image.
        poppler_path: Optional Poppler binary directory on Windows.

    Returns:
        Ordered list of generated page image paths.
    """

    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)

    if not pdf_path.exists():
        raise FileNotFoundError(f"Input PDF does not exist: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(f"Input must be a PDF file: {pdf_path}")

    output_dir.mkdir(parents=True, exist_ok=True)
    fmt = fmt.lower().lstrip(".")

    resolved_poppler_path = Path(poppler_path) if poppler_path else get_poppler_path()
    if resolved_poppler_path is not None and not is_valid_poppler_path(resolved_poppler_path):
        raise RuntimeError(
            "The configured Poppler folder is invalid. It must contain "
            "pdfinfo.exe and pdftoppm.exe."
        )

    try:
        pages = convert_from_path(
            str(pdf_path),
            dpi=int(dpi),
            fmt=fmt,
            poppler_path=str(resolved_poppler_path) if resolved_poppler_path else None,
        )
    except PDFInfoNotInstalledError as exc:
        raise RuntimeError(
            "Poppler is required by pdf2image but was not found. "
            "Place Poppler in poppler/Library/bin or tools/poppler/Library/bin, "
            "or select the Poppler bin folder in Settings."
        ) from exc
    except (PDFPageCountError, PDFSyntaxError) as exc:
        raise RuntimeError(f"Could not read PDF pages from {pdf_path}: {exc}") from exc

    if not pages:
        raise RuntimeError(f"No pages were produced from {pdf_path}.")

    image_paths: list[Path] = []
    for index, page in enumerate(pages, start=1):
        page_path = output_dir / f"page_{index:03d}.{fmt}"
        if page.mode not in {"L", "RGB"}:
            page = page.convert("RGB")
        page.save(page_path)
        image_paths.append(page_path)
        LOGGER.debug("Rendered page %d to %s.", index, page_path)

    return image_paths
