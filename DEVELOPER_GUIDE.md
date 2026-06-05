# Developer Guide

# PDF Document Enhancement Using Digital Image Processing Techniques

## 1. Overview

This project is a modular desktop application for enhancing scanned PDF documents using classical digital image processing. It is implemented in Python 3.11+ and uses PySide6 for the GUI. The processing pipeline is separated from the interface, allowing the enhancement modules to be tested, extended, and reused independently.

## 2. Architecture

The project follows a clean modular architecture:

```text
main.py
project_paths.py
config.py
gui/
enhancement/
evaluation/
pdf_utils/
assets/
reports/
poppler/
```

The GUI layer collects user input and creates a `ProcessingRequest`. The worker layer executes the pipeline in a background thread. The enhancement layer performs image processing. The evaluation layer computes metrics and generates reports. The PDF utility layer handles PDF rendering and reconstruction.

## 3. Main Modules

### 3.1 `main.py`

Responsibilities:

- Configure logging.
- Log project root, detected Poppler path, reports directory, and temp directory.
- Create the PySide6 application.
- Load preferences.
- Launch `MainWindow`.

### 3.2 `project_paths.py`

Responsibilities:

- Centralize all portable path handling.
- Support PyInstaller through `sys._MEIPASS`.
- Detect project-local Poppler.
- Validate Poppler folders.
- Return writable reports, temp, and output directories.

Important functions:

- `get_project_root()`
- `get_writable_root()`
- `is_valid_poppler_path()`
- `get_poppler_path()`
- `resolve_poppler_path()`
- `get_reports_dir()`
- `get_temp_dir()`
- `get_default_output_dir()`

### 3.3 `config.py`

Defines `EnhancementConfig`, the central configuration dataclass used by the pipeline. It contains DPI, Poppler path, denoising method, contrast method, gamma value, sharpening method, thresholding method, morphology settings, and report directory.

## 4. GUI Architecture

### 4.1 `gui/main_window.py`

`MainWindow` is the main GUI class. It provides:

- Header section.
- Input/output controls.
- Processing options panel.
- Progress and results section.
- Preview area.
- Report Viewer tab.
- Settings tab.
- Drag-and-drop PDF support.
- Poppler browse fallback.
- Theme switching.

### 4.2 `gui/widgets/options_panel.py`

`OptionsPanel` converts user-selected controls into an `EnhancementConfig`.

Key methods:

- `build_config()`
- `ocr_enabled()`
- `comparison_report_enabled()`

### 4.3 `gui/widgets/preview.py`

Contains:

- `ZoomableImageView`
- `ComparisonPreview`

These classes display original and enhanced page previews with zoom and fit-to-window support.

### 4.4 `gui/widgets/report_viewer.py`

`ReportViewer` displays generated report cards for each page. It renders original/enhanced images and histograms inside the application.

### 4.5 `gui/preferences.py`

`AppPreferences` stores persistent user settings as JSON. Preferences include:

- Theme
- DPI
- Last folders
- Default output directory
- Report directory
- Poppler path
- Tesseract executable
- Window size

## 5. Background Worker

### 5.1 `DocumentEnhancementWorker`

Located in `gui/worker.py`, this class performs all processing without blocking the GUI.

Signals:

- `progressChanged(int)`
- `statusChanged(str)`
- `pageChanged(int, int)`
- `previewReady(int, str, str)`
- `reportPageReady(int, str, str)`
- `finished(object)`
- `failed(str, str)`

The worker performs:

1. Request validation.
2. Optional OCR configuration.
3. PDF page rendering.
4. Per-page enhancement.
5. PDF reconstruction.
6. Metrics and report generation.
7. Summary emission.

## 6. Processing Workflow

The processing workflow is:

```text
Input PDF
-> convert_pdf_to_images()
-> preprocess_page()
-> apply_denoise()
-> apply_contrast()
-> gamma_correction()
-> apply_sharpen()
-> apply_threshold()
-> apply_morphology()
-> save_page_image()
-> images_to_pdf()
-> compare_quality()
-> create reports
```

## 7. Enhancement Package

### 7.1 `enhancement/preprocess.py`

Provides:

- `to_grayscale()`
- `detect_skew_angle()`
- `rotate_image()`
- `deskew()`
- `crop_borders()`
- `preprocess_page()`

### 7.2 `enhancement/denoise.py`

Provides:

- `median_filter()`
- `gaussian_filter()`
- `bilateral_filter()`
- `apply_denoise()`

### 7.3 `enhancement/histogram.py`

Provides:

- `histogram_equalization()`
- `clahe_enhancement()`
- `compare_contrast_methods()`
- `apply_contrast()`

### 7.4 `enhancement/gamma.py`

Provides:

- `gamma_correction()`

### 7.5 `enhancement/sharpen.py`

Provides:

- `laplacian_sharpening()`
- `unsharp_masking()`
- `apply_sharpen()`

### 7.6 `enhancement/threshold.py`

Provides:

- `global_threshold()`
- `adaptive_threshold()`
- `apply_threshold()`

### 7.7 `enhancement/morphology.py`

Provides:

- `opening()`
- `closing()`
- `apply_morphology()`

### 7.8 `enhancement/pipeline.py`

Provides:

- `PageProcessingResult`
- `load_page_image()`
- `enhance_image()`
- `save_page_image()`
- `enhance_page()`

## 8. Evaluation Package

### 8.1 `evaluation/metrics.py`

Computes:

- Contrast score
- Sharpness score
- Noise estimation
- Percent changes
- Per-page quality comparisons

### 8.2 `evaluation/ocr_evaluation.py`

Performs optional Tesseract OCR evaluation and returns `OcrResult`.

### 8.3 `evaluation/report.py`

Generates:

- Page visual reports
- Contrast comparison images
- Comparison PDF
- Metrics CSV
- Markdown report

## 9. PDF Utilities

### 9.1 `pdf_utils/pdf_to_images.py`

Uses pdf2image and Poppler to convert PDF pages into images. It uses `project_paths.get_poppler_path()` when no explicit Poppler path is provided.

### 9.2 `pdf_utils/images_to_pdf.py`

Uses img2pdf to reconstruct enhanced page images into the final enhanced PDF. Temporary files are created under `project_paths.get_temp_dir()`.

## 10. Poppler Auto-Detection System

Poppler is resolved in this order:

1. Valid path saved in preferences.
2. `project_root/poppler/Library/bin`.
3. `project_root/tools/poppler/Library/bin`.
4. GUI browse prompt.

Validation requires:

```text
pdfinfo.exe
pdftoppm.exe
```

This design removes hardcoded absolute paths and supports source-code execution and PyInstaller builds.

## 11. Error Handling

Important error-handling paths:

- Missing input PDF: GUI warning.
- Invalid output path: GUI warning.
- Missing Poppler: GUI prompt and settings fallback.
- Invalid Poppler folder: GUI error message.
- Worker failure: `failed` signal triggers message box.
- Tesseract missing: OCR module returns unavailable result instead of crashing.

## 12. Extending the Project

### 12.1 Adding a New Denoising Filter

1. Add the function to `enhancement/denoise.py`.
2. Add a new literal value in `config.py`.
3. Add the option to `OptionsPanel`.
4. Extend `apply_denoise()`.
5. Add documentation and tests.

### 12.2 Adding a New Metric

1. Implement the metric in `evaluation/metrics.py`.
2. Include it in `compare_quality()`.
3. Add it to `write_metrics_csv()`.
4. Add it to `write_markdown_report()`.

### 12.3 Adding a New Report View

1. Extend `evaluation/report.py` to generate the artifact.
2. Add a widget or card in `gui/widgets/report_viewer.py`.
3. Emit a worker signal if live UI updates are required.

### 12.4 Adding Batch PDF Processing

Recommended design:

- Add a batch request dataclass.
- Let `DocumentEnhancementWorker` process a queue of `ProcessingRequest` instances.
- Add aggregate report generation.
- Add batch controls in `MainWindow`.

## 13. Packaging

The project includes:

- `pdf_document_enhancer.spec`
- `build_windows.ps1`
- `build_tools/create_windows_icon.py`

Build command:

```powershell
.\build_windows.ps1 -Clean
```

The PyInstaller spec includes project assets and project-local Poppler directories when present.

## 14. Recommended Development Practices

- Keep processing functions independent from GUI code.
- Keep all filesystem roots in `project_paths.py`.
- Validate user paths before starting workers.
- Avoid blocking operations in the GUI thread.
- Prefer dataclasses for structured request/result objects.
- Add tests for mathematical transformations and file utilities.
- Keep report generation deterministic and reproducible.
