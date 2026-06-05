# PDF Document Enhancement Report

- Original PDF: `C:\Users\ZakariaSakr\Desktop\Enhancement\H.pdf`
- Enhanced PDF: `C:\Users\ZakariaSakr\Documents\PDF Document Enhancement Using Digital Image Processing Techniques\output\H_enhanced.pdf`
- Comparison PDF: `C:\Users\ZakariaSakr\Documents\PDF Document Enhancement Using Digital Image Processing Techniques\reports\comparison_report.pdf`

## Processing Configuration

| Setting | Value |
|---|---|
| dpi | `500` |
| image_format | `png` |
| poppler_path | `C:\Users\ZakariaSakr\Documents\PDF Document Enhancement Using Digital Image Processing Techniques\poppler\Library\bin` |
| deskew | `True` |
| min_skew_angle | `0.2` |
| max_skew_angle | `15.0` |
| border_crop | `True` |
| border_margin | `12` |
| denoise_method | `median` |
| median_kernel_size | `3` |
| gaussian_kernel_size | `5` |
| gaussian_sigma | `0.0` |
| bilateral_diameter | `9` |
| bilateral_sigma_color | `75.0` |
| bilateral_sigma_space | `75.0` |
| contrast_method | `clahe` |
| clahe_clip_limit | `2.0` |
| clahe_tile_grid_size | `(8, 8)` |
| gamma | `2.5` |
| sharpen_method | `unsharp` |
| laplacian_strength | `0.6` |
| unsharp_amount | `1.4` |
| unsharp_sigma | `1.0` |
| threshold_method | `adaptive` |
| global_threshold_value | `None` |
| adaptive_block_size | `35` |
| adaptive_c | `11` |
| morphology_enabled | `True` |
| morphology_kernel_size | `2` |
| morphology_iterations | `1` |
| morphology_opening | `True` |
| morphology_closing | `True` |
| report_dir | `C:\Users\ZakariaSakr\Documents\PDF Document Enhancement Using Digital Image Processing Techniques\reports` |

## Per-Page Metrics

| Page | Skew Angle | Cropped | Contrast Before | Contrast After | Contrast Improvement % | Sharpness Before | Sharpness After | Noise Before | Noise After | OCR Conf. Before | OCR Conf. After |
|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.00 | yes | 98.15 | 58.43 | -40.47 | 795.83 | 3129.26 | 0.00 | 0.00 | N/A | N/A |

## Visual Reports

- Page 1: `C:\Users\ZakariaSakr\Documents\PDF Document Enhancement Using Digital Image Processing Techniques\reports\visual_pages\page_001_comparison.png`
- Page 1 contrast comparison: `C:\Users\ZakariaSakr\Documents\PDF Document Enhancement Using Digital Image Processing Techniques\reports\contrast_comparisons\page_001_contrast_methods.png`
