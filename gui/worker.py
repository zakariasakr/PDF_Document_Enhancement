"""Background workers for PDF enhancement."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PySide6.QtCore import QObject, Signal, Slot

from config import EnhancementConfig
from project_paths import get_temp_dir, is_valid_poppler_path

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True, frozen=True)
class ProcessingRequest:
    """All user selections required for one enhancement job."""

    input_pdf: Path
    output_pdf: Path
    pages_dir: Path
    report_dir: Path
    config: EnhancementConfig
    run_ocr: bool
    comparison_report: bool
    tesseract_cmd: str = ""
    ocr_lang: str = "eng"


@dataclass(slots=True, frozen=True)
class ProcessingSummary:
    """Final processing result returned to the UI."""

    pages_processed: int
    elapsed_seconds: float
    output_pdf: Path
    output_folder: Path
    report_dir: Path
    report_markdown: Path
    metrics_csv: Path
    comparison_pdf: Path | None


class DocumentEnhancementWorker(QObject):
    """Run the PDF enhancement pipeline without blocking the UI thread."""

    progressChanged = Signal(int)
    statusChanged = Signal(str)
    pageChanged = Signal(int, int)
    previewReady = Signal(int, str, str)
    reportPageReady = Signal(int, str, str)
    finished = Signal(object)
    failed = Signal(str, str)

    def __init__(self, request: ProcessingRequest) -> None:
        super().__init__()
        self.request = request

    @Slot()
    def run(self) -> None:
        """Execute the full enhancement workflow."""

        started_at = time.perf_counter()
        try:
            self._validate_request()
            self._configure_optional_ocr()

            from pdf_utils.images_to_pdf import images_to_pdf
            from pdf_utils.pdf_to_images import convert_pdf_to_images

            work_dir = self._work_dir()
            original_pages_dir = work_dir / "original_pages"
            self._emit_status("Converting PDF pages...", 3)
            LOGGER.info("Using Poppler path: %s", self.request.config.poppler_path)

            original_page_paths = convert_pdf_to_images(
                self.request.input_pdf,
                original_pages_dir,
                dpi=self.request.config.dpi,
                fmt=self.request.config.image_format,
                poppler_path=self.request.config.poppler_path,
            )
            total_pages = len(original_page_paths)
            if total_pages == 0:
                raise RuntimeError("The selected PDF did not produce any pages.")

            processed_pages = []
            self.request.pages_dir.mkdir(parents=True, exist_ok=True)
            for index, original_page_path in enumerate(original_page_paths, start=1):
                self.pageChanged.emit(index, total_pages)
                progress_base = 8 + int(((index - 1) / total_pages) * 64)
                enhanced_page_path = self.request.pages_dir / f"page_{index:03d}.png"
                result = self._process_page(
                    page_number=index,
                    total_pages=total_pages,
                    original_path=original_page_path,
                    enhanced_path=enhanced_page_path,
                    progress_base=progress_base,
                )
                processed_pages.append(result)
                self.previewReady.emit(
                    index,
                    str(result.original_path),
                    str(result.enhanced_path),
                )
                self.reportPageReady.emit(
                    index,
                    str(result.original_path),
                    str(result.enhanced_path),
                )

            self._emit_status("Generating output PDF...", 76)
            images_to_pdf(
                [result.enhanced_path for result in processed_pages],
                self.request.output_pdf,
                dpi=self.request.config.dpi,
            )

            self._emit_status("Generating evaluation report...", 84)
            report_paths = self._generate_reports(processed_pages)

            elapsed_seconds = time.perf_counter() - started_at
            summary = ProcessingSummary(
                pages_processed=len(processed_pages),
                elapsed_seconds=elapsed_seconds,
                output_pdf=self.request.output_pdf,
                output_folder=self.request.output_pdf.parent,
                report_dir=self.request.report_dir,
                report_markdown=report_paths["report_markdown"],
                metrics_csv=report_paths["metrics_csv"],
                comparison_pdf=report_paths["comparison_pdf"],
            )
            self._emit_status("Enhancement completed successfully.", 100)
            self.finished.emit(summary)
        except Exception as exc:
            LOGGER.exception("Enhancement worker failed.")
            self.failed.emit("Document enhancement failed", str(exc))

    def _validate_request(self) -> None:
        input_pdf = self.request.input_pdf
        output_pdf = self.request.output_pdf
        if not input_pdf.exists():
            raise FileNotFoundError(f"Input PDF does not exist: {input_pdf}")
        if input_pdf.suffix.lower() != ".pdf":
            raise ValueError("The input file must be a PDF document.")
        if output_pdf.suffix.lower() != ".pdf":
            raise ValueError("The output file must use the .pdf extension.")
        if self.request.config.dpi <= 0:
            raise ValueError("Rendering DPI must be greater than zero.")
        if self.request.config.gamma <= 0:
            raise ValueError("Gamma must be greater than zero.")
        if not is_valid_poppler_path(self.request.config.poppler_path):
            raise RuntimeError(
                "Poppler is not configured. Select a Poppler bin folder that "
                "contains pdfinfo.exe and pdftoppm.exe."
            )

        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        self.request.report_dir.mkdir(parents=True, exist_ok=True)

    def _configure_optional_ocr(self) -> None:
        if not self.request.run_ocr or not self.request.tesseract_cmd:
            return
        import pytesseract

        pytesseract.pytesseract.tesseract_cmd = self.request.tesseract_cmd

    def _work_dir(self) -> Path:
        return get_temp_dir() / f"{self.request.output_pdf.stem}_work"

    def _emit_status(self, message: str, progress: int | None = None) -> None:
        self.statusChanged.emit(message)
        if progress is not None:
            self.progressChanged.emit(max(0, min(100, progress)))

    def _page_progress(
        self,
        progress_base: int,
        total_pages: int,
        stage: int,
        stage_count: int = 8,
    ) -> int:
        per_page = max(1, int(64 / max(total_pages, 1)))
        return min(75, progress_base + int(per_page * stage / stage_count))

    def _process_page(
        self,
        *,
        page_number: int,
        total_pages: int,
        original_path: Path,
        enhanced_path: Path,
        progress_base: int,
    ) -> Any:
        from enhancement.denoise import apply_denoise
        from enhancement.gamma import gamma_correction
        from enhancement.histogram import apply_contrast
        from enhancement.morphology import apply_morphology
        from enhancement.pipeline import PageProcessingResult, load_page_image, save_page_image
        from enhancement.preprocess import preprocess_page
        from enhancement.sharpen import apply_sharpen
        from enhancement.threshold import apply_threshold

        config = self.request.config
        image = load_page_image(original_path)

        self._emit_status(
            f"Page {page_number}/{total_pages}: preprocessing and deskewing...",
            self._page_progress(progress_base, total_pages, 1),
        )
        preprocessed = preprocess_page(
            image,
            deskew_enabled=config.deskew,
            border_crop_enabled=config.border_crop,
            min_skew_angle=config.min_skew_angle,
            max_skew_angle=config.max_skew_angle,
            border_margin=config.border_margin,
        )

        denoise_label = {
            "median": "Applying median filter...",
            "gaussian": "Applying Gaussian filter...",
            "bilateral": "Applying bilateral filter...",
            "none": "Skipping noise removal...",
        }[config.denoise_method]
        self._emit_status(
            f"Page {page_number}/{total_pages}: {denoise_label}",
            self._page_progress(progress_base, total_pages, 2),
        )
        result = apply_denoise(preprocessed.image, config)

        contrast_label = {
            "histogram": "Applying Histogram Equalization...",
            "clahe": "Applying CLAHE...",
            "none": "Skipping contrast enhancement...",
        }[config.contrast_method]
        self._emit_status(
            f"Page {page_number}/{total_pages}: {contrast_label}",
            self._page_progress(progress_base, total_pages, 3),
        )
        result = apply_contrast(result, config)

        self._emit_status(
            f"Page {page_number}/{total_pages}: applying Gamma Correction...",
            self._page_progress(progress_base, total_pages, 4),
        )
        result = gamma_correction(result, config.gamma)

        sharpen_label = {
            "laplacian": "Applying Laplacian sharpening...",
            "unsharp": "Applying Unsharp Mask...",
            "none": "Skipping sharpening...",
        }[config.sharpen_method]
        self._emit_status(
            f"Page {page_number}/{total_pages}: {sharpen_label}",
            self._page_progress(progress_base, total_pages, 5),
        )
        result = apply_sharpen(result, config)

        threshold_label = {
            "global": "Applying Global Thresholding...",
            "adaptive": "Applying Adaptive Thresholding...",
            "none": "Skipping thresholding...",
        }[config.threshold_method]
        self._emit_status(
            f"Page {page_number}/{total_pages}: {threshold_label}",
            self._page_progress(progress_base, total_pages, 6),
        )
        result = apply_threshold(result, config)

        if config.threshold_method != "none" and config.morphology_enabled:
            self._emit_status(
                f"Page {page_number}/{total_pages}: applying morphological processing...",
                self._page_progress(progress_base, total_pages, 7),
            )
            result = apply_morphology(result, config)

        save_page_image(result, enhanced_path)
        self.progressChanged.emit(self._page_progress(progress_base, total_pages, 8))
        return PageProcessingResult(
            page_number=page_number,
            original_path=original_path,
            enhanced_path=enhanced_path,
            skew_angle=preprocessed.skew_angle,
            cropped=preprocessed.cropped,
        )

    def _generate_reports(self, processed_pages: list[Any]) -> dict[str, Path | None]:
        from evaluation.metrics import compare_quality
        from evaluation.ocr_evaluation import evaluate_ocr
        from evaluation.report import (
            create_comparison_pdf,
            create_contrast_methods_report,
            create_page_visual_report,
            write_markdown_report,
            write_metrics_csv,
        )

        visual_dir = self.request.report_dir / "visual_pages"
        contrast_dir = self.request.report_dir / "contrast_comparisons"
        ocr_dir = self.request.report_dir / "ocr_text"
        page_rows: list[dict[str, Any]] = []
        page_pairs: list[tuple[int, Path, Path]] = []

        total_pages = max(len(processed_pages), 1)
        for index, result in enumerate(processed_pages, start=1):
            self.pageChanged.emit(index, len(processed_pages))
            self._emit_status(
                f"Page {index}/{len(processed_pages)}: computing evaluation metrics...",
                84 + int((index - 1) / total_pages * 10),
            )
            metrics = compare_quality(result.original_path, result.enhanced_path)

            visual_report = create_page_visual_report(
                result.original_path,
                result.enhanced_path,
                visual_dir / f"page_{result.page_number:03d}_comparison.png",
                result.page_number,
            )
            contrast_report = create_contrast_methods_report(
                result.original_path,
                contrast_dir / f"page_{result.page_number:03d}_contrast_methods.png",
                result.page_number,
            )

            row: dict[str, Any] = {
                "page": result.page_number,
                "original_image": str(result.original_path),
                "enhanced_image": str(result.enhanced_path),
                "visual_report": str(visual_report),
                "contrast_report": str(contrast_report),
                "skew_angle": result.skew_angle,
                "cropped": result.cropped,
                **metrics,
            }

            if self.request.run_ocr:
                self._emit_status(
                    f"Page {index}/{len(processed_pages)}: running OCR evaluation...",
                    88 + int((index - 1) / total_pages * 6),
                )
                original_ocr = evaluate_ocr(
                    result.original_path,
                    lang=self.request.ocr_lang,
                )
                enhanced_ocr = evaluate_ocr(
                    result.enhanced_path,
                    lang=self.request.ocr_lang,
                )
                row.update(self._ocr_fields("original", original_ocr))
                row.update(self._ocr_fields("enhanced", enhanced_ocr))

                ocr_dir.mkdir(parents=True, exist_ok=True)
                (ocr_dir / f"page_{result.page_number:03d}_original.txt").write_text(
                    original_ocr.text,
                    encoding="utf-8",
                )
                (ocr_dir / f"page_{result.page_number:03d}_enhanced.txt").write_text(
                    enhanced_ocr.text,
                    encoding="utf-8",
                )

            page_rows.append(row)
            page_pairs.append(
                (result.page_number, result.original_path, result.enhanced_path)
            )

        comparison_pdf = None
        if self.request.comparison_report:
            self._emit_status("Generating side-by-side comparison report...", 96)
            comparison_pdf = create_comparison_pdf(
                page_pairs,
                self.request.report_dir / "comparison_report.pdf",
            )

        metrics_csv = write_metrics_csv(page_rows, self.request.report_dir / "metrics.csv")
        report_markdown = write_markdown_report(
            page_rows,
            self.request.config,
            self.request.report_dir / "report.md",
            enhanced_pdf=self.request.output_pdf,
            original_pdf=self.request.input_pdf,
            comparison_pdf=comparison_pdf,
        )

        return {
            "metrics_csv": metrics_csv,
            "report_markdown": report_markdown,
            "comparison_pdf": comparison_pdf,
        }

    def _ocr_fields(self, prefix: str, result: Any) -> dict[str, Any]:
        return {
            f"ocr_available_{prefix}": result.available,
            f"ocr_confidence_{prefix}": result.average_confidence,
            f"ocr_accuracy_{prefix}": result.accuracy_percent,
            f"ocr_error_{prefix}": result.error,
        }
