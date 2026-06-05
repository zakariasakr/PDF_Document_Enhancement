# User Manual

# PDF Document Enhancement Using Digital Image Processing Techniques

## 1. Purpose of the Application

PDF Document Enhancement is a desktop application for improving the readability of low-quality scanned PDF documents. It is intended for scanned pages, mobile-photographed documents, weakly contrasted text, noisy pages, and documents affected by skew or uneven lighting.

The application uses classical digital image processing methods and produces:

- An enhanced PDF document.
- Enhanced page images.
- Visual comparison reports.
- Histogram comparisons.
- Optional OCR evaluation output.

## 2. System Requirements

### 2.1 Software Requirements

- Windows, Linux, or macOS.
- Python 3.11 or newer when running from source.
- PySide6 and the packages listed in `requirements.txt`.
- Poppler for PDF rendering.
- Optional Tesseract OCR for OCR evaluation.

### 2.2 Required Python Packages

Install dependencies with:

```powershell
pip install -r requirements.txt
```

The dependency list includes:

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

## 3. Installing Poppler

Poppler is required because the application converts PDF pages to images before enhancement.

The application automatically searches for Poppler in:

```text
project_root/poppler/Library/bin
project_root/tools/poppler/Library/bin
```

The selected Poppler folder must contain:

```text
pdfinfo.exe
pdftoppm.exe
```

If Poppler is not found, the application will show a dialog and ask the user to browse for the Poppler `bin` folder.

## 4. First Run

Start the application with:

```powershell
python main.py
```

At startup, the application logs:

- Project root
- Detected Poppler path
- Reports directory
- Temporary working directory

If PySide6 is not installed, the application displays an installation message in the terminal.

## 5. Main Window Overview

The main window contains:

- Header section with application title and subtitle.
- Input PDF section.
- Output section.
- Processing options panel.
- Progress section.
- Results section.
- Side-by-side preview area.
- Report Viewer tab.
- Settings tab.
- Light and dark theme controls.

## 6. Selecting an Input PDF

There are two ways to select a PDF:

1. Click `Browse` in the Input PDF section.
2. Drag and drop a PDF file onto the application window.

The Start button remains disabled until a valid PDF file is selected.

## 7. Choosing an Output Location

Click `Browse` in the Output section and select a folder. The application automatically suggests an enhanced PDF filename using the input PDF name.

Example:

```text
Input:  document.pdf
Output: document_enhanced.pdf
```

The default output directory is provided by `project_paths.get_default_output_dir()`.

## 8. Configuring Enhancement Settings

The Processing Options panel allows the user to configure the enhancement pipeline.

### 8.1 Noise Removal

Available options:

- Disabled
- Median Filter
- Gaussian Filter
- Bilateral Filter

Recommended default: Median Filter.

### 8.2 Contrast Enhancement

Available options:

- Disabled
- Histogram Equalization
- CLAHE

Recommended default: CLAHE.

### 8.3 Brightness

Enable or disable Gamma Correction and adjust the gamma slider. Values greater than 1 brighten the document.

### 8.4 Sharpening

Available options:

- Disabled
- Laplacian
- Unsharp Mask

Recommended default: Unsharp Mask.

### 8.5 Thresholding

Available options:

- Disabled
- Global Threshold
- Adaptive Threshold

Recommended default: Adaptive Threshold.

### 8.6 Additional Options

The following checkboxes may be enabled:

- Deskew
- Border Removal
- Morphological Processing
- OCR Evaluation
- Comparison Report

## 9. Running Enhancement

After selecting an input PDF and output path:

1. Confirm processing settings.
2. Click `Start Enhancement`.
3. Wait while the background worker processes pages.

The interface remains responsive because processing runs in `DocumentEnhancementWorker` on a separate Qt thread.

## 10. Progress Messages

During processing, the application displays status messages such as:

- Converting PDF pages...
- Page 1/3: preprocessing and deskewing...
- Page 1/3: Applying CLAHE...
- Page 1/3: Applying Adaptive Thresholding...
- Generating output PDF...
- Generating evaluation report...
- Enhancement completed successfully.

## 11. Preview Area

The preview area displays:

- Original page on the left.
- Enhanced page on the right.

Available preview controls:

- Zoom In
- Zoom Out
- Fit to Window

## 12. Report Viewer

The Report Viewer tab displays page-level report cards. Each card contains:

- Original page image.
- Enhanced page image.
- Histogram before enhancement.
- Histogram after enhancement.

## 13. Generated Files

For an output named `document_enhanced.pdf`, typical generated files include:

```text
output/document_enhanced.pdf
output/document_enhanced_pages/page_001.png
temp/document_enhanced_work/original_pages/page_001.png
reports/metrics.csv
reports/report.md
reports/visual_pages/page_001_comparison.png
reports/contrast_comparisons/page_001_contrast_methods.png
reports/comparison_report.pdf
```

## 14. Running OCR Evaluation

To run OCR evaluation:

1. Install Tesseract OCR.
2. Open the Settings tab.
3. Select the Tesseract executable if it is not on the system path.
4. Enable `OCR Evaluation` in the Processing Options panel.
5. Run enhancement.

OCR text output is saved under:

```text
reports/ocr_text/
```

## 15. Settings Page

The Settings page shows:

- Project root.
- Detected Poppler path.
- Effective Poppler path.
- Manual Poppler bin folder.
- Default output folder.
- Reports folder.
- Tesseract executable.
- Rendering DPI.

Click `Save Settings` after making changes.

## 16. Troubleshooting

### 16.1 Poppler Could Not Be Found

Cause:

- Poppler is missing or placed in the wrong folder.

Solution:

- Place Poppler at `poppler/Library/bin`, or
- Place Poppler at `tools/poppler/Library/bin`, or
- Select the Poppler `bin` folder in Settings.

### 16.2 Invalid Poppler Folder

Cause:

- The selected folder does not contain `pdfinfo.exe` and `pdftoppm.exe`.

Solution:

- Select the actual Poppler `Library/bin` folder.

### 16.3 Start Button Is Disabled

Cause:

- No valid input PDF is selected.
- Output path is missing or does not end with `.pdf`.
- Processing is already running.

Solution:

- Select a valid PDF and output location.

### 16.4 OCR Evaluation Does Not Work

Cause:

- Tesseract is not installed or not configured.

Solution:

- Install Tesseract and set its executable path in Settings.

### 16.5 GUI Does Not Launch

Cause:

- PySide6 is not installed.

Solution:

```powershell
pip install -r requirements.txt
```

## 17. Recommended Settings

For most scanned documents:

- Noise Removal: Median Filter
- Contrast Enhancement: CLAHE
- Gamma: 1.0 to 1.3
- Sharpening: Unsharp Mask
- Thresholding: Adaptive Threshold
- Deskew: Enabled
- Border Removal: Enabled
- Morphological Processing: Enabled

