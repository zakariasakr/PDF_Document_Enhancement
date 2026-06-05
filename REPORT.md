# PDF Document Enhancement Using Digital Image Processing Techniques

## Cover Page

**Project Title:** PDF Document Enhancement Using Digital Image Processing Techniques

**Project Type:** Advanced Digital Image Processing Course Project

**Application Domain:** Document image enhancement, scanned document restoration, PDF preprocessing, and OCR-oriented image improvement

**Implementation Language:** Python 3.11+

**Core Libraries:** OpenCV, NumPy, Pillow, pdf2image, img2pdf, matplotlib, pytesseract, scikit-image, PySide6

**Architecture:** Desktop GUI application with modular image-processing pipeline and background worker execution

**Submission Format:** IEEE-style technical project report

---

## Abstract

Low-quality scanned PDF documents are common in academic, administrative, and archival environments. Such documents often suffer from uneven illumination, blur, noise, skew, page borders, weak contrast, and poor text/background separation. These degradations reduce readability and may significantly reduce the accuracy of optical character recognition systems. This project presents a complete desktop application titled **PDF Document Enhancement Using Digital Image Processing Techniques**, designed to enhance poorly scanned or mobile-photographed PDF documents using classical digital image processing methods rather than artificial intelligence or deep learning.

The system converts each PDF page into an image, applies a configurable processing pipeline, saves enhanced page images, reconstructs a new improved PDF, and generates evaluation reports. The pipeline includes grayscale conversion, skew detection, deskewing, border removal, denoising by median, Gaussian, or bilateral filtering, contrast enhancement by Histogram Equalization or Contrast Limited Adaptive Histogram Equalization, gamma correction, sharpening by Laplacian or unsharp masking, document binarization by global or adaptive thresholding, and morphological cleanup. The application also includes optional OCR evaluation using Tesseract and visual report generation with original/enhanced page comparisons and histograms.

The software is implemented as a professional PySide6 desktop application. Processing runs in a background thread to maintain GUI responsiveness. A centralized `project_paths.py` module provides portable path management, including project-local Poppler auto-detection for PDF rendering. Evaluation metrics include contrast improvement, sharpness score, noise estimation, and optional OCR confidence comparison. The result is a modular, extensible, and portable document enhancement system suitable for postgraduate-level study and practical document preprocessing workflows.

**Keywords:** Document enhancement, digital image processing, PDF preprocessing, adaptive thresholding, CLAHE, morphology, OCR, PySide6, OpenCV.

---

## Acknowledgment

The completion of this project was supported by foundational concepts from digital image processing, computer vision, software engineering, and human-computer interaction. The project also relies on open-source tools and libraries, including OpenCV for image processing, NumPy for numerical computation, pdf2image and Poppler for PDF rendering, img2pdf for reconstruction, matplotlib for report visualization, scikit-image for image quality estimation, pytesseract for OCR evaluation, and PySide6 for the desktop application interface.

---

## Table of Contents

1. Introduction
2. Literature Review
3. System Analysis and Design
4. Methodology
5. Implementation Details
6. Experimental Results and Evaluation
7. Conclusion and Future Work
8. References

---

## List of Figures

| Figure | Description |
|---|---|
| Figure 1 | High-level application architecture |
| Figure 2 | Module interaction diagram |
| Figure 3 | Data flow diagram |
| Figure 4 | Document enhancement processing pipeline |
| Figure 5 | UML class diagram |
| Figure 6 | UML activity diagram |
| Figure 7 | Original page placeholder |
| Figure 8 | Enhanced page placeholder |
| Figure 9 | Histogram comparison placeholder |

---

## List of Tables

| Table | Description |
|---|---|
| Table 1 | Functional requirements |
| Table 2 | Main project modules |
| Table 3 | Image processing techniques |
| Table 4 | Evaluation metrics |
| Table 5 | OCR comparison placeholder |
| Table 6 | Performance metrics placeholder |

---

# Chapter 1: Introduction

## 1.1 Background

PDF documents remain one of the most widely used formats for academic, administrative, legal, and archival communication. Although many PDFs are digitally generated, a large number are produced through scanners or mobile phone cameras. These scanned PDFs are essentially containers of raster document images. Their quality depends on capture conditions such as lighting, focus, camera angle, scanner calibration, page cleanliness, and paper texture.

Low-quality scanned documents may exhibit noise, skew, weak contrast, nonuniform illumination, shadows, borders, blur, and poor separation between foreground text and background paper. These factors reduce human readability and degrade OCR performance. Enhancing such documents is therefore an important application of digital image processing.

This project addresses the problem by implementing a complete classical image-processing system. It avoids AI and deep learning methods to emphasize interpretable, mathematically grounded techniques appropriate for an Advanced Digital Image Processing course.

## 1.2 Problem Statement

The problem is to develop a system that accepts a low-quality scanned PDF document, processes all pages automatically, and generates a new enhanced PDF with improved readability. The system must support multi-page PDFs, provide configurable image enhancement techniques, generate evaluation reports, and remain usable through a professional desktop interface.

## 1.3 Project Objectives

The primary objectives are:

- Convert every page of an input PDF into an image.
- Apply classical digital image processing techniques to enhance page quality.
- Support configurable denoising, contrast enhancement, brightness correction, sharpening, thresholding, and morphology.
- Reconstruct processed pages into a new enhanced PDF.
- Generate page-level evaluation metrics and visual comparison reports.
- Provide optional OCR evaluation using Tesseract.
- Provide a modern PySide6 desktop application with responsive background processing.
- Ensure portability through centralized path management and Poppler auto-detection.

## 1.4 Scope

The system focuses on raster scanned document enhancement. It is not designed to edit digitally generated PDF text layers or perform semantic document understanding. The enhancement process is based on intensity transformation, spatial filtering, thresholding, morphology, and document image metrics.

## 1.5 Significance

This project demonstrates how classical image processing remains highly relevant for real-world document restoration. It also shows how academic image-processing algorithms can be integrated into a complete software product with GUI design, threading, reporting, error handling, and packaging support.

---

# Chapter 2: Literature Review

## 2.1 Document Image Enhancement

Document image enhancement has long been studied in image processing and pattern recognition. Traditional document restoration systems aim to improve readability by removing noise, correcting skew, enhancing contrast, and binarizing text. Unlike natural image enhancement, document enhancement usually prioritizes text clarity, background uniformity, and OCR suitability.

## 2.2 Spatial Filtering

Spatial filtering modifies a pixel based on neighboring pixels. Median filtering is widely used for impulse noise because it preserves edges better than linear averaging. Gaussian filtering smooths random noise but may blur text edges. Bilateral filtering reduces noise while preserving edges by combining spatial and intensity-domain weighting.

## 2.3 Contrast Enhancement

Histogram Equalization redistributes intensity values to improve global contrast. However, global equalization can over-enhance background noise in documents. CLAHE improves local contrast while limiting amplification, making it more suitable for unevenly illuminated scanned pages.

## 2.4 Thresholding and Binarization

Thresholding separates foreground text from background. Global thresholding works well when illumination is uniform. Adaptive thresholding computes local thresholds and is more robust for mobile-captured pages with shadows or illumination gradients. Otsu's method is often used to compute an optimal global threshold automatically.

## 2.5 Morphological Image Processing

Morphological operations operate on image shapes. Opening removes small noise components, while closing fills small gaps in strokes. These operations are especially useful after document binarization to improve text consistency.

## 2.6 OCR-Oriented Preprocessing

OCR engines such as Tesseract are sensitive to skew, blur, low contrast, and background noise. Preprocessing can improve OCR confidence by producing cleaner text boundaries and reducing visual artifacts. However, over-processing may remove thin strokes, so configurable parameters are necessary.

---

# Chapter 3: System Analysis and Design

## 3.1 Functional Requirements

| ID | Requirement | Implementation |
|---|---|---|
| FR1 | Accept PDF input | `pdf_utils/pdf_to_images.py` |
| FR2 | Support multi-page PDFs | `convert_pdf_to_images()` returns ordered page paths |
| FR3 | Enhance each page | `enhancement` package |
| FR4 | Save processed pages | `save_page_image()` |
| FR5 | Reconstruct PDF | `pdf_utils/images_to_pdf.py` |
| FR6 | Provide GUI | `gui/main_window.py` |
| FR7 | Run processing in background | `DocumentEnhancementWorker` |
| FR8 | Generate reports | `evaluation/report.py` |
| FR9 | Evaluate quality | `evaluation/metrics.py` |
| FR10 | Auto-detect Poppler | `project_paths.py` |

## 3.2 Non-Functional Requirements

- **Portability:** No hardcoded absolute paths are required.
- **Responsiveness:** Processing is executed in a background thread.
- **Maintainability:** Processing modules are separated by function.
- **Extensibility:** New filters or metrics can be added with limited changes.
- **Usability:** GUI includes file selection, drag-and-drop, progress, previews, settings, and reports.
- **Reliability:** Invalid paths and missing Poppler are handled with user-friendly dialogs.

## 3.3 High-Level Architecture Diagram

```mermaid
flowchart LR
    "User" --> "PySide6 GUI"
    "PySide6 GUI" --> "Processing Request"
    "Processing Request" --> "Background Worker"
    "Background Worker" --> "PDF Utilities"
    "Background Worker" --> "Enhancement Pipeline"
    "Background Worker" --> "Evaluation Modules"
    "PDF Utilities" --> "Poppler"
    "Enhancement Pipeline" --> "Enhanced Page Images"
    "Evaluation Modules" --> "Reports"
    "Enhanced Page Images" --> "PDF Reconstruction"
    "PDF Reconstruction" --> "Enhanced PDF"
```

## 3.4 Module Interaction Diagram

```mermaid
flowchart TB
    "main.py" --> "gui.main_window.MainWindow"
    "MainWindow" --> "gui.widgets.OptionsPanel"
    "MainWindow" --> "gui.widgets.ComparisonPreview"
    "MainWindow" --> "gui.widgets.ReportViewer"
    "MainWindow" --> "gui.worker.DocumentEnhancementWorker"
    "DocumentEnhancementWorker" --> "pdf_utils.pdf_to_images"
    "DocumentEnhancementWorker" --> "enhancement.preprocess"
    "DocumentEnhancementWorker" --> "enhancement.denoise"
    "DocumentEnhancementWorker" --> "enhancement.histogram"
    "DocumentEnhancementWorker" --> "enhancement.gamma"
    "DocumentEnhancementWorker" --> "enhancement.sharpen"
    "DocumentEnhancementWorker" --> "enhancement.threshold"
    "DocumentEnhancementWorker" --> "enhancement.morphology"
    "DocumentEnhancementWorker" --> "pdf_utils.images_to_pdf"
    "DocumentEnhancementWorker" --> "evaluation.metrics"
    "DocumentEnhancementWorker" --> "evaluation.report"
    "DocumentEnhancementWorker" --> "evaluation.ocr_evaluation"
    "project_paths.py" --> "main.py"
    "project_paths.py" --> "pdf_utils.pdf_to_images"
    "project_paths.py" --> "gui.main_window"
```

## 3.5 Data Flow Diagram

```mermaid
flowchart LR
    "Input PDF" --> "PDF Page Rendering"
    "PDF Page Rendering" --> "Original Page Images"
    "Original Page Images" --> "Enhancement Pipeline"
    "Enhancement Pipeline" --> "Enhanced Page Images"
    "Original Page Images" --> "Evaluation"
    "Enhanced Page Images" --> "Evaluation"
    "Enhanced Page Images" --> "PDF Reconstruction"
    "Evaluation" --> "Metrics CSV"
    "Evaluation" --> "Markdown Report"
    "Evaluation" --> "Visual Report Images"
    "PDF Reconstruction" --> "Enhanced PDF"
```

## 3.6 Processing Pipeline Diagram

```mermaid
flowchart TD
    A["PDF input"] --> B["Convert pages to images"]
    B --> C["Grayscale conversion"]
    C --> D["Deskew"]
    D --> E["Border removal"]
    E --> F["Noise removal"]
    F --> G["Contrast enhancement"]
    G --> H["Gamma correction"]
    H --> I["Sharpening"]
    I --> J["Thresholding"]
    J --> K["Morphological processing"]
    K --> L["Save enhanced page image"]
    L --> M["Reconstruct enhanced PDF"]
    L --> N["Evaluation reports"]
```

## 3.7 UML Class Diagram (PlantUML)

```plantuml
@startuml
class EnhancementConfig {
  dpi: int
  poppler_path: str
  denoise_method: str
  contrast_method: str
  gamma: float
  sharpen_method: str
  threshold_method: str
  morphology_enabled: bool
}

class AppPreferences {
  theme: str
  dpi: int
  default_output_dir: str
  report_dir: str
  poppler_path: str
  tesseract_cmd: str
  load()
  save()
}

class MainWindow {
  start_processing()
  refresh_poppler_status()
  save_settings_page()
  open_enhanced_pdf()
}

class OptionsPanel {
  build_config()
  ocr_enabled()
  comparison_report_enabled()
}

class DocumentEnhancementWorker {
  run()
  _validate_request()
  _process_page()
  _generate_reports()
}

class ProcessingRequest {
  input_pdf: Path
  output_pdf: Path
  pages_dir: Path
  report_dir: Path
  config: EnhancementConfig
}

class ProcessingSummary {
  pages_processed: int
  elapsed_seconds: float
  output_pdf: Path
}

class PageProcessingResult {
  page_number: int
  original_path: Path
  enhanced_path: Path
  skew_angle: float
  cropped: bool
}

MainWindow --> OptionsPanel
MainWindow --> DocumentEnhancementWorker
MainWindow --> AppPreferences
DocumentEnhancementWorker --> ProcessingRequest
DocumentEnhancementWorker --> ProcessingSummary
DocumentEnhancementWorker --> PageProcessingResult
ProcessingRequest --> EnhancementConfig
@enduml
```

## 3.8 UML Activity Diagram (PlantUML)

```plantuml
@startuml
start
:Launch application;
:Load preferences;
:Detect project-local Poppler;
if (Poppler configured?) then (yes)
  :Enable processing;
else (no)
  :Prompt user to select Poppler bin folder;
endif
:User selects PDF;
:User selects output location;
:User configures enhancement options;
:Start background worker;
:Render PDF pages;
while (More pages?) is (yes)
  :Preprocess page;
  :Apply denoising;
  :Apply contrast enhancement;
  :Apply gamma correction;
  :Apply sharpening;
  :Apply thresholding;
  :Apply morphology;
  :Save enhanced image;
  :Update preview and report viewer;
endwhile (no)
:Reconstruct enhanced PDF;
:Compute metrics and reports;
:Display completion summary;
stop
@enduml
```

---

# Chapter 4: Methodology

## 4.1 PDF to Image Conversion

The application uses `pdf2image.convert_from_path()` to render each page of the input PDF into a raster image. Poppler provides the underlying rendering tools. The project-local Poppler path is resolved by `project_paths.get_poppler_path()` or by saved user preferences. Each rendered page is saved in the temporary work directory as an ordered image file.

## 4.2 Grayscale Conversion

Input page images are converted to grayscale using OpenCV. Grayscale conversion reduces the dimensionality of the image while preserving luminance information needed for document processing.

## 4.3 Deskewing

Deskewing estimates the rotation angle of the document. The implementation thresholds the page using Otsu's method, extracts foreground pixels, and uses `cv2.minAreaRect()` to estimate orientation. If the correction angle is within safe limits, an affine rotation is applied.

## 4.4 Border Removal

Border removal uses a foreground mask generated from dark pixels. Morphological closing joins nearby content, and `cv2.boundingRect()` computes a content bounding box. A safety margin is retained to avoid cutting text.

## 4.5 Median Filtering

Median filtering replaces each pixel by the median value of its neighborhood. It is effective for salt-and-pepper noise:

```text
g(x, y) = median{ f(i, j) | (i, j) in N(x, y) }
```

## 4.6 Gaussian Filtering

Gaussian filtering smooths image noise using a weighted average:

```text
G(x, y) = (1 / (2*pi*sigma^2)) * exp(-(x^2 + y^2) / (2*sigma^2))
```

The output is the convolution of the image with the Gaussian kernel.

## 4.7 Bilateral Filtering

Bilateral filtering combines spatial closeness and intensity similarity. It preserves edges better than Gaussian filtering:

```text
I'(p) = (1 / Wp) * sum I(q) * exp(-||p-q||^2 / (2*sigma_s^2)) * exp(-(I(p)-I(q))^2 / (2*sigma_r^2))
```

## 4.8 Histogram Equalization

Histogram Equalization improves global contrast by redistributing gray levels. For gray level `k`, the cumulative distribution is:

```text
CDF(k) = sum_{i=0}^{k} p(i)
```

The transformed intensity is:

```text
s_k = round((L - 1) * CDF(k))
```

where `L` is the number of gray levels.

## 4.9 CLAHE

Contrast Limited Adaptive Histogram Equalization divides the image into tiles and applies local histogram equalization with clipping. The clipping step prevents excessive amplification of noise. In this project, CLAHE is the default contrast enhancement method because scanned pages often have nonuniform lighting.

## 4.10 Gamma Correction

Gamma correction applies a power-law transformation:

```text
s = c * r^(1/gamma)
```

where `r` is the normalized input intensity, `s` is the output intensity, and `gamma` controls brightness. Values greater than 1 brighten the page in the implementation.

## 4.11 Unsharp Masking

Unsharp masking sharpens edges by subtracting a blurred version of the image:

```text
sharp = original + amount * (original - blurred)
```

This enhances high-frequency text details.

## 4.12 Laplacian Sharpening

Laplacian sharpening uses the second spatial derivative:

```text
sharp = image - alpha * Laplacian(image)
```

The Laplacian emphasizes regions of rapid intensity change, such as text edges.

## 4.13 Global Thresholding

Global thresholding converts the grayscale image into a binary image:

```text
g(x, y) = 255 if f(x, y) >= T else 0
```

If no fixed threshold is provided, Otsu's method is used.

## 4.14 Adaptive Thresholding

Adaptive thresholding computes a local threshold for each pixel based on a neighborhood. The implemented method uses adaptive Gaussian thresholding:

```text
T(x, y) = weighted_mean_N(x,y) - C
```

This is suitable for documents with uneven lighting and shadows.

## 4.15 Morphological Operations

Morphology improves binary text quality. Erosion and dilation are the primitive operations:

```text
A erosion B = { z | B_z subset A }
A dilation B = { z | (B_hat)_z intersects A }
```

Opening is erosion followed by dilation:

```text
A open B = (A erosion B) dilation B
```

Closing is dilation followed by erosion:

```text
A close B = (A dilation B) erosion B
```

Opening removes small isolated noise, while closing fills small gaps in text strokes.

## 4.16 OCR Evaluation

The optional OCR module uses pytesseract. It extracts recognized text and average confidence values from original and enhanced images. If ground truth is supplied in future extensions, similarity-based OCR accuracy can be computed.

## 4.17 PDF Reconstruction

Enhanced page images are combined into a final PDF using `img2pdf`. Image modes are normalized when needed to ensure compatibility.

---

# Chapter 5: Implementation Details

## 5.1 Entry Point

`main.py` launches the PySide6 application. At startup it logs the project root, detected Poppler path, reports directory, and temporary directory using functions from `project_paths.py`.

## 5.2 Portable Path Management

`project_paths.py` implements:

- `get_project_root()`: returns `sys._MEIPASS` for PyInstaller or the source root.
- `get_poppler_path()`: searches `poppler/Library/bin` and `tools/poppler/Library/bin`.
- `is_valid_poppler_path()`: verifies `pdfinfo.exe` and `pdftoppm.exe`.
- `get_reports_dir()`: returns a writable reports directory.
- `get_temp_dir()`: returns a writable temporary work directory.
- `get_default_output_dir()`: returns a writable output directory.

## 5.3 GUI Layer

The GUI is implemented in `gui/main_window.py`. It includes:

- Header with title and subtitle.
- Input and output selection panels.
- Processing options panel.
- Preview panel with zoom controls.
- Progress and results sections.
- Report Viewer tab.
- Settings tab for Poppler, output, reports, Tesseract, and DPI.

## 5.4 Worker Thread

`DocumentEnhancementWorker` in `gui/worker.py` runs the processing pipeline in a background Qt thread. It emits progress, status, page, preview, report, success, and failure signals. This prevents the GUI from freezing during PDF rendering or page enhancement.

## 5.5 Configuration

`EnhancementConfig` in `config.py` stores processing options such as denoising method, contrast method, gamma, sharpening method, thresholding method, morphology settings, DPI, Poppler path, and report directory.

## 5.6 Enhancement Modules

The `enhancement/` package is divided by technique:

| Module | Purpose |
|---|---|
| `common.py` | Shared image validation and kernel helpers |
| `preprocess.py` | Grayscale conversion, deskewing, border crop |
| `denoise.py` | Median, Gaussian, bilateral filters |
| `histogram.py` | Histogram Equalization and CLAHE |
| `gamma.py` | Gamma correction |
| `sharpen.py` | Laplacian and unsharp sharpening |
| `threshold.py` | Global and adaptive thresholding |
| `morphology.py` | Opening and closing |
| `pipeline.py` | Page-level processing wrapper |

## 5.7 Evaluation Modules

The `evaluation/` package includes:

- `metrics.py`: contrast, sharpness, noise estimation.
- `ocr_evaluation.py`: optional Tesseract OCR evaluation.
- `report.py`: visual report images, contrast comparisons, metrics CSV, Markdown report, and comparison PDF.

## 5.8 PDF Utilities

The `pdf_utils/` package includes:

- `pdf_to_images.py`: renders PDF pages using pdf2image and Poppler.
- `images_to_pdf.py`: reconstructs the enhanced PDF using img2pdf.

---

# Chapter 6: Experimental Results and Evaluation

## 6.1 Experimental Setup

The application is designed to evaluate low-quality scanned PDF files. A typical experiment should use one or more scanned PDF pages containing text, borders, noise, skew, and uneven illumination.

## 6.2 Visual Results Placeholders

### Figure 7: Original PDF Page Image

Placeholder:

```text
Insert original rendered page image here.
Example generated file: temp/<document>_work/original_pages/page_001.png
```

### Figure 8: Enhanced Page Image

Placeholder:

```text
Insert enhanced page image here.
Example generated file: output/<document>_enhanced_pages/page_001.png
```

### Figure 9: Histogram Comparison

Placeholder:

```text
Insert histogram comparison image here.
Example generated file: reports/visual_pages/page_001_comparison.png
```

## 6.3 Quantitative Metrics

| Metric | Description | Source Module |
|---|---|---|
| Contrast | Standard deviation of grayscale intensities | `evaluation.metrics.contrast_score()` |
| Sharpness | Variance of the Laplacian | `evaluation.metrics.sharpness_score()` |
| Noise | Estimated sigma using scikit-image | `evaluation.metrics.noise_estimation()` |
| OCR Confidence | Average Tesseract word confidence | `evaluation.ocr_evaluation.evaluate_ocr()` |

## 6.4 Performance Metrics Placeholder

| Test PDF | Pages | DPI | Filter | Contrast Method | Threshold | Time (s) | Output Size |
|---|---:|---:|---|---|---|---:|---:|
| Sample 1 | TBD | 300 | Median | CLAHE | Adaptive | TBD | TBD |
| Sample 2 | TBD | 300 | Bilateral | CLAHE | Adaptive | TBD | TBD |

## 6.5 OCR Comparison Placeholder

| Page | OCR Confidence Before | OCR Confidence After | Accuracy Before | Accuracy After |
|---:|---:|---:|---:|---:|
| 1 | TBD | TBD | TBD | TBD |
| 2 | TBD | TBD | TBD | TBD |

## 6.6 Discussion

The expected improvement is higher text-background separation, cleaner binary text strokes, improved contrast, and more stable OCR confidence. Adaptive thresholding is expected to perform better than global thresholding when page illumination varies. CLAHE is expected to improve local contrast, while morphology can remove isolated noise and restore broken text strokes. Excessive filtering or thresholding may remove thin characters, so the GUI exposes configurable options.

---

# Chapter 7: Conclusion and Future Work

## 7.1 Conclusion

This project successfully implements a portable, professional desktop application for enhancing scanned PDF documents using classical digital image processing. It integrates PDF rendering, preprocessing, filtering, contrast enhancement, brightness correction, sharpening, thresholding, morphology, PDF reconstruction, OCR evaluation, and report generation. The implementation demonstrates how theoretical image processing concepts can be combined with modern software engineering practices to produce a complete end-to-end system.

## 7.2 Future Work

Future improvements may include:

- Automatic parameter selection based on page quality.
- Page orientation correction for 90-degree rotations.
- Shadow removal and illumination field estimation.
- Batch processing of multiple PDFs.
- Export presets for OCR-focused and print-focused enhancement.
- Ground-truth OCR accuracy workflow.
- PDF/A export support.
- More advanced document boundary detection.
- Unit tests and integration tests.
- Native installers for Windows.

---

# References

[1] R. C. Gonzalez and R. E. Woods, *Digital Image Processing*, 4th ed., Pearson, 2018.

[2] N. Otsu, "A Threshold Selection Method from Gray-Level Histograms," *IEEE Transactions on Systems, Man, and Cybernetics*, vol. 9, no. 1, pp. 62-66, 1979.

[3] K. Zuiderveld, "Contrast Limited Adaptive Histogram Equalization," in *Graphics Gems IV*, Academic Press, 1994.

[4] OpenCV Documentation, "Image Filtering, Thresholding, Morphological Transformations, and Geometric Transformations."

[5] scikit-image Documentation, "Image Restoration and Noise Estimation."

[6] Tesseract OCR Documentation, "Optical Character Recognition Engine."

[7] Poppler Documentation, "PDF Rendering Utilities."

[8] Qt for Python Documentation, "PySide6 Widgets and Threading."
