# Presentation Outline

# PDF Document Enhancement Using Digital Image Processing Techniques

## Slide 1: Title Slide

**Title:** PDF Document Enhancement Using Digital Image Processing Techniques

**Subtitle:** Classical image processing approach for improving scanned PDF readability

**Content:**

- Course: Advanced Digital Image Processing
- Implementation: Python desktop application
- Core technologies: OpenCV, PySide6, Poppler, Tesseract OCR

**Suggested Visual:**

- Application logo or screenshot of the main GUI.

**Speaker Notes:**

Introduce the project as an end-to-end system that enhances poor-quality scanned PDFs and reconstructs an improved document.

---

## Slide 2: Problem Statement

**Content:**

- Scanned PDFs often suffer from blur, noise, skew, shadows, low contrast, and borders.
- Poor image quality reduces readability.
- OCR systems perform poorly on degraded document images.
- Manual enhancement is slow and inconsistent.

**Suggested Visual:**

- Placeholder: original low-quality scanned page.

**Speaker Notes:**

Explain that scanned PDFs are image-based and therefore require image processing before readability or OCR can improve.

---

## Slide 3: Project Objectives

**Content:**

- Convert PDF pages into images.
- Apply classical image processing to every page.
- Generate an enhanced PDF.
- Save enhanced page images.
- Produce visual and metric-based reports.
- Provide a professional desktop GUI.
- Avoid deep learning models.

**Suggested Visual:**

- Objective checklist.

---

## Slide 4: System Architecture

**Content:**

- GUI layer: PySide6 main window and widgets.
- Worker layer: background processing thread.
- Enhancement layer: image processing modules.
- PDF utilities: page rendering and reconstruction.
- Evaluation layer: metrics, OCR, and report generation.
- Path layer: portable Poppler and output management.

**Suggested Visual:**

```mermaid
flowchart LR
    "GUI" --> "Worker"
    "Worker" --> "PDF Utilities"
    "Worker" --> "Enhancement"
    "Worker" --> "Evaluation"
    "PDF Utilities" --> "Enhanced PDF"
    "Evaluation" --> "Reports"
```

---

## Slide 5: User Interface

**Content:**

- Input PDF selection with drag-and-drop.
- Output path selection.
- Processing options panel.
- Light and dark themes.
- Settings tab.
- Side-by-side preview.
- Report Viewer tab.

**Suggested Visual:**

- Placeholder: main window screenshot.

**Speaker Notes:**

Emphasize that the application is designed as a professional desktop tool rather than a command-line script.

---

## Slide 6: Processing Pipeline

**Content:**

1. PDF to image conversion
2. Grayscale conversion
3. Deskewing
4. Border removal
5. Noise removal
6. Contrast enhancement
7. Gamma correction
8. Sharpening
9. Thresholding
10. Morphology
11. PDF reconstruction

**Suggested Visual:**

```mermaid
flowchart TD
    A["PDF"] --> B["Page Images"]
    B --> C["Preprocessing"]
    C --> D["Enhancement"]
    D --> E["Thresholding"]
    E --> F["Morphology"]
    F --> G["Enhanced PDF"]
```

---

## Slide 7: Preprocessing

**Content:**

- Grayscale conversion reduces complexity.
- Deskewing estimates document rotation using foreground pixels.
- Border removal crops unnecessary margins while preserving content.

**Suggested Visual:**

- Before/after deskew placeholder.

**Speaker Notes:**

Describe preprocessing as the stage that prepares pages for reliable filtering and thresholding.

---

## Slide 8: Noise Removal

**Content:**

- Median Filter: removes salt-and-pepper noise.
- Gaussian Filter: smooths random noise.
- Bilateral Filter: smooths while preserving text edges.

**Suggested Visual:**

- Comparison of denoising filters.

**Speaker Notes:**

Explain that the user can select the filter depending on document degradation.

---

## Slide 9: Contrast and Brightness Enhancement

**Content:**

- Histogram Equalization improves global contrast.
- CLAHE improves local contrast and limits noise amplification.
- Gamma Correction adjusts brightness using a power-law transformation.

**Formula:**

```text
s = c * r^(1/gamma)
```

**Suggested Visual:**

- Histogram before and after enhancement.

---

## Slide 10: Sharpening and Thresholding

**Content:**

- Unsharp Masking enhances text detail.
- Laplacian Sharpening emphasizes edges.
- Global Thresholding separates foreground and background using one threshold.
- Adaptive Thresholding handles uneven lighting using local thresholds.

**Suggested Visual:**

- Enhanced grayscale page and binary output.

---

## Slide 11: Morphological Processing

**Content:**

- Opening removes small isolated noise.
- Closing fills small gaps in text strokes.
- Morphology improves binary text quality after thresholding.

**Concepts:**

```text
Opening = Erosion followed by Dilation
Closing = Dilation followed by Erosion
```

**Suggested Visual:**

- Binary text before and after morphology.

---

## Slide 12: Evaluation and Reports

**Content:**

- Contrast improvement.
- Sharpness score.
- Noise estimation.
- Optional OCR confidence comparison.
- Visual reports with original/enhanced pages and histograms.

**Suggested Table:**

| Metric | Before | After | Change |
|---|---:|---:|---:|
| Contrast | TBD | TBD | TBD |
| Sharpness | TBD | TBD | TBD |
| Noise | TBD | TBD | TBD |

---

## Slide 13: Portability and Packaging

**Content:**

- Centralized path management in `project_paths.py`.
- Poppler auto-detection:
  - `poppler/Library/bin`
  - `tools/poppler/Library/bin`
- PyInstaller compatibility using `sys._MEIPASS`.
- Windows executable build script.

**Suggested Visual:**

- Portable folder structure diagram.

---

## Slide 14: Results

**Content:**

- Original page placeholder.
- Enhanced page placeholder.
- Histogram comparison placeholder.
- OCR comparison placeholder.

**Suggested Visual Layout:**

| Original | Enhanced |
|---|---|
| Insert image | Insert image |

**Speaker Notes:**

Present actual generated artifacts from `reports/visual_pages` and `reports/metrics.csv`.

---

## Slide 15: Conclusion and Future Work

**Content:**

- The project successfully enhances scanned PDFs using classical image processing.
- The GUI provides professional usability.
- The system generates enhanced PDFs and evaluation reports.
- Future work:
  - Batch processing
  - Shadow removal
  - Automatic parameter tuning
  - More OCR evaluation workflows
  - Native installer generation

**Closing Statement:**

The project demonstrates the practical value of classical digital image processing in modern document enhancement applications.
