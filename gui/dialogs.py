"""Application dialogs."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from gui.preferences import AppPreferences
from project_paths import get_reports_dir


class SettingsDialog(QDialog):
    """Settings dialog for paths and processing defaults."""

    def __init__(self, preferences: AppPreferences, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setMinimumWidth(620)
        self.preferences = preferences

        self.dpi_spin = QSpinBox()
        self.dpi_spin.setRange(72, 600)
        self.dpi_spin.setValue(preferences.dpi)
        self.dpi_spin.setSuffix(" DPI")

        self.default_output_edit = QLineEdit(preferences.default_output_dir)
        self.report_dir_edit = QLineEdit(preferences.report_dir)
        self.poppler_edit = QLineEdit(preferences.poppler_path)
        self.tesseract_edit = QLineEdit(preferences.tesseract_cmd)

        form = QFormLayout()
        form.addRow("Rendering resolution", self.dpi_spin)
        form.addRow("Default output folder", self._folder_row(self.default_output_edit))
        form.addRow("Report folder", self._folder_row(self.report_dir_edit))
        form.addRow("Poppler bin folder", self._folder_row(self.poppler_edit))
        form.addRow("Tesseract executable", self._file_row(self.tesseract_edit))

        note = QLabel(
            "Poppler is required for PDF page rendering. Tesseract is only "
            "needed when OCR evaluation is enabled."
        )
        note.setWordWrap(True)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(note)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def _folder_row(self, line_edit: QLineEdit) -> QWidget:
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(lambda _checked=False: self._choose_folder(line_edit))
        layout.addWidget(line_edit, 1)
        layout.addWidget(browse_button)
        return container

    def _file_row(self, line_edit: QLineEdit) -> QWidget:
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(lambda _checked=False: self._choose_file(line_edit))
        layout.addWidget(line_edit, 1)
        layout.addWidget(browse_button)
        return container

    def _choose_folder(self, line_edit: QLineEdit) -> None:
        initial = line_edit.text().strip() or str(Path.home())
        folder = QFileDialog.getExistingDirectory(self, "Select Folder", initial)
        if folder:
            line_edit.setText(folder)

    def _choose_file(self, line_edit: QLineEdit) -> None:
        initial = line_edit.text().strip() or str(Path.home())
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Executable",
            initial,
            "Executables (*.exe);;All Files (*)",
        )
        if file_path:
            line_edit.setText(file_path)

    def updated_preferences(self) -> AppPreferences:
        """Return preferences with dialog edits applied."""

        self.preferences.dpi = self.dpi_spin.value()
        self.preferences.default_output_dir = self.default_output_edit.text().strip()
        self.preferences.report_dir = self.report_dir_edit.text().strip() or str(get_reports_dir())
        self.preferences.poppler_path = self.poppler_edit.text().strip()
        self.preferences.tesseract_cmd = self.tesseract_edit.text().strip()
        return self.preferences
