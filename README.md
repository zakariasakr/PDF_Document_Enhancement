# PDF Document Enhancement Using Digital Image Processing Techniques

A professional desktop application for enhancing low-quality scanned PDF
documents using classical digital image processing techniques. The project
converts PDF pages to images, applies a configurable enhancement pipeline,
reconstructs an improved PDF, and generates evaluation reports with visual and
quantitative comparisons.

This project avoids AI and deep learning frameworks. It is suitable for
Advanced Digital Image Processing coursework, postgraduate diploma projects,
and master's-level demonstrations of practical document image enhancement.

## Features

- Modern PySide6 desktop GUI
- Light and dark theme support
- Drag-and-drop PDF input
- Background processing thread to keep the UI responsive
- Multi-page PDF support
- Project-local Poppler auto-detection
- Side-by-side original/enhanced preview
- Zoom In, Zoom Out, and Fit to Window controls
- In-app Settings page
- In-app Report Viewer tab
- Enhanced PDF reconstruction
- Per-page enhanced image export
- Visual report generation
- Histogram comparison reports
- Optional OCR evaluation using Tesseract
- Windows executable packaging with PyInstaller

## Image Processing Pipeline

The application implements the following classical techniques:

- PDF to image conversion
- Grayscale conversion
- Deskewing
- Border removal
- Median filtering
- Gaussian filtering
- Bilateral filtering
- Histogram Equalization
- CLAHE
- Gamma correction
- Unsharp masking
- Laplacian sharpening
- Global thresholding
- Adaptive thresholding
- Morphological opening and closing
- OCR evaluation
- PDF reconstruction

## Screenshots

> Replace these placeholders with actual screenshots from your run.

| Main Window | Settings Page |
|---|---|
| `docs/screenshots/main_window.png` | `docs/screenshots/settings_page.png` |

| Original vs Enhanced Preview | Report Viewer |
|---|---|
| `docs/screenshots/preview.png` | `docs/screenshots/report_viewer.png` |

## Project Structure

```text
project_root/
├── main.py
├── project_paths.py
├── config.py
├── REPORT.md
├── USER_MANUAL.md
├── DEVELOPER_GUIDE.md
├── PRESENTATION_OUTLINE.md
├── README.md
├── requirements.txt
├── pdf_document_enhancer.spec
├── build_windows.ps1
├── gui/
│   ├── main_window.py
│   ├── worker.py
│   ├── preferences.py
│   ├── styles.py
│   └── widgets/
├── enhancement/
│   ├── preprocess.py
│   ├── denoise.py
│   ├── histogram.py
│   ├── gamma.py
│   ├── sharpen.py
│   ├── threshold.py
│   ├── morphology.py
│   └── pipeline.py
├── evaluation/
│   ├── metrics.py
│   ├── ocr_evaluation.py
│   └── report.py
├── pdf_utils/
│   ├── pdf_to_images.py
│   └── images_to_pdf.py
├── poppler/
│   └── Library/
│       └── bin/
├── reports/
├── temp/
└── output/
```

## Portable Poppler Setup

The application automatically searches for Poppler in:

```text
project_root/poppler/Library/bin
project_root/tools/poppler/Library/bin
```

The Poppler `bin` folder must contain:

```text
pdfinfo.exe
pdftoppm.exe
```

If Poppler is not found, the GUI asks the user to browse for the correct folder.

## Installation

Create a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Running the Application

```powershell
python main.py
```

Basic workflow:

1. Select or drag-and-drop a PDF.
2. Choose an output folder.
3. Select processing options.
4. Confirm Poppler path in Settings if needed.
5. Click `Start Enhancement`.
6. Review preview and reports.
7. Open the enhanced PDF or output folder.

## Dependencies

- Python 3.11+
- OpenCV
- NumPy
- Pillow
- pdf2image
- img2pdf
- matplotlib
- pytesseract
- scikit-image
- PySide6
- PyInstaller
- Poppler
- Optional Tesseract OCR

## Generated Outputs

Typical outputs include:

```text
output/<document>_enhanced.pdf
output/<document>_enhanced_pages/page_001.png
temp/<document>_enhanced_work/original_pages/page_001.png
reports/metrics.csv
reports/report.md
reports/visual_pages/page_001_comparison.png
reports/contrast_comparisons/page_001_contrast_methods.png
reports/comparison_report.pdf
reports/ocr_text/
```

## Building a Windows Executable

Run:

```powershell
.\build_windows.ps1 -Clean
```

The executable is generated at:

```text
dist/PDFDocumentEnhancement/PDFDocumentEnhancement.exe
```

## Documentation

- [Academic Project Report](REPORT.md)
- [User Manual](USER_MANUAL.md)
- [Developer Guide](DEVELOPER_GUIDE.md)
- [Presentation Outline](PRESENTATION_OUTLINE.md)

## Troubleshooting

### Poppler could not be found

Place Poppler in `poppler/Library/bin`, or select the Poppler `bin` folder in
the Settings page.

### Invalid Poppler folder

The selected folder must contain `pdfinfo.exe` and `pdftoppm.exe`.

### GUI does not launch

Install PySide6 and other dependencies:

```powershell
pip install -r requirements.txt
```

### OCR evaluation does not work

Install Tesseract OCR and configure the executable path in Settings.

### Start button is disabled

Check that:

- The input file exists.
- The input file is a PDF.
- The output path ends with `.pdf`.
- Processing is not already running.

## Future Improvements

- Batch processing for multiple PDFs
- Automatic parameter optimization
- Shadow removal
- Advanced page boundary detection
- PDF/A export
- More OCR accuracy workflows
- Unit and integration tests
- Native installer generation

## References

- Rafael C. Gonzalez and Richard E. Woods, *Digital Image Processing*
- Otsu thresholding
- Contrast Limited Adaptive Histogram Equalization
- OpenCV documentation
- scikit-image documentation
- Tesseract OCR documentation
- Qt for Python documentation
