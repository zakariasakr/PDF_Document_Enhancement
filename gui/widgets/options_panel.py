"""Processing options panel."""

from __future__ import annotations

from pathlib import Path
from typing import cast

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QRadioButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from config import (
    ContrastMethod,
    DenoiseMethod,
    EnhancementConfig,
    SharpenMethod,
    ThresholdMethod,
)


class OptionsPanel(QWidget):
    """Widget containing all image-processing controls."""

    optionsChanged = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._denoise_buttons: dict[str, QRadioButton] = {}
        self._contrast_buttons: dict[str, QRadioButton] = {}
        self._sharpen_buttons: dict[str, QRadioButton] = {}
        self._threshold_buttons: dict[str, QRadioButton] = {}

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.addWidget(self._method_group("Noise Removal", self._denoise_buttons, {
            "none": "Disabled",
            "median": "Median Filter",
            "gaussian": "Gaussian Filter",
            "bilateral": "Bilateral Filter",
        }, "median"))
        layout.addWidget(self._method_group("Contrast Enhancement", self._contrast_buttons, {
            "none": "Disabled",
            "histogram": "Histogram Equalization",
            "clahe": "CLAHE",
        }, "clahe"))
        layout.addWidget(self._brightness_group())
        layout.addWidget(self._method_group("Sharpening", self._sharpen_buttons, {
            "none": "Disabled",
            "laplacian": "Laplacian",
            "unsharp": "Unsharp Mask",
        }, "unsharp"))
        layout.addWidget(self._method_group("Thresholding", self._threshold_buttons, {
            "none": "Disabled",
            "global": "Global Threshold",
            "adaptive": "Adaptive Threshold",
        }, "adaptive"))
        layout.addWidget(self._additional_group())
        layout.addStretch(1)

    def _method_group(
        self,
        title: str,
        target: dict[str, QRadioButton],
        labels: dict[str, str],
        default: str,
    ) -> QGroupBox:
        group_box = QGroupBox(title)
        group = QButtonGroup(group_box)
        group.setExclusive(True)
        layout = QVBoxLayout(group_box)
        layout.setSpacing(8)

        for index, (value, label) in enumerate(labels.items()):
            button = QRadioButton(label)
            button.setProperty("method_value", value)
            group.addButton(button, index)
            target[value] = button
            layout.addWidget(button)
            button.toggled.connect(lambda _checked: self.optionsChanged.emit())

        target[default].setChecked(True)
        return group_box

    def _brightness_group(self) -> QGroupBox:
        group_box = QGroupBox("Brightness")
        layout = QVBoxLayout(group_box)

        self.gamma_check = QCheckBox("Gamma Correction")
        self.gamma_check.setChecked(True)
        self.gamma_check.toggled.connect(self._set_gamma_enabled)
        self.gamma_check.toggled.connect(lambda _checked: self.optionsChanged.emit())

        row = QHBoxLayout()
        self.gamma_slider = QSlider()
        self.gamma_slider.setOrientation(Qt.Orientation.Horizontal)
        self.gamma_slider.setRange(50, 250)
        self.gamma_slider.setSingleStep(5)
        self.gamma_slider.setPageStep(10)
        self.gamma_slider.setValue(100)
        self.gamma_slider.valueChanged.connect(self._update_gamma_label)
        self.gamma_slider.valueChanged.connect(lambda _value: self.optionsChanged.emit())

        self.gamma_value_label = QLabel("1.00")
        self.gamma_value_label.setMinimumWidth(44)

        row.addWidget(QLabel("Gamma"))
        row.addWidget(self.gamma_slider, 1)
        row.addWidget(self.gamma_value_label)

        layout.addWidget(self.gamma_check)
        layout.addLayout(row)
        return group_box

    def _additional_group(self) -> QGroupBox:
        group_box = QGroupBox("Additional")
        layout = QVBoxLayout(group_box)

        self.deskew_check = QCheckBox("Deskew")
        self.border_check = QCheckBox("Border Removal")
        self.morphology_check = QCheckBox("Morphological Processing")
        self.ocr_check = QCheckBox("OCR Evaluation")
        self.comparison_check = QCheckBox("Comparison Report")

        for checkbox in (
            self.deskew_check,
            self.border_check,
            self.morphology_check,
            self.comparison_check,
        ):
            checkbox.setChecked(True)

        self.ocr_check.setChecked(False)

        for checkbox in (
            self.deskew_check,
            self.border_check,
            self.morphology_check,
            self.ocr_check,
            self.comparison_check,
        ):
            checkbox.toggled.connect(lambda _checked: self.optionsChanged.emit())
            layout.addWidget(checkbox)

        return group_box

    def _set_gamma_enabled(self, enabled: bool) -> None:
        self.gamma_slider.setEnabled(enabled)
        self.gamma_value_label.setEnabled(enabled)

    def _update_gamma_label(self, value: int) -> None:
        self.gamma_value_label.setText(f"{value / 100:.2f}")

    def _selected_method(self, buttons: dict[str, QRadioButton]) -> str:
        for value, button in buttons.items():
            if button.isChecked():
                return value
        return "none"

    def build_config(
        self,
        *,
        dpi: int,
        poppler_path: str | None,
        report_dir: Path,
    ) -> EnhancementConfig:
        """Create an EnhancementConfig from the current UI state."""

        gamma_value = self.gamma_slider.value() / 100 if self.gamma_check.isChecked() else 1.0
        return EnhancementConfig(
            dpi=dpi,
            poppler_path=poppler_path or None,
            deskew=self.deskew_check.isChecked(),
            border_crop=self.border_check.isChecked(),
            denoise_method=cast(DenoiseMethod, self._selected_method(self._denoise_buttons)),
            contrast_method=cast(ContrastMethod, self._selected_method(self._contrast_buttons)),
            gamma=gamma_value,
            sharpen_method=cast(SharpenMethod, self._selected_method(self._sharpen_buttons)),
            threshold_method=cast(ThresholdMethod, self._selected_method(self._threshold_buttons)),
            morphology_enabled=self.morphology_check.isChecked(),
            report_dir=report_dir,
        )

    def ocr_enabled(self) -> bool:
        """Return whether OCR evaluation should be run."""

        return self.ocr_check.isChecked()

    def comparison_report_enabled(self) -> bool:
        """Return whether the comparison PDF report should be generated."""

        return self.comparison_check.isChecked()
