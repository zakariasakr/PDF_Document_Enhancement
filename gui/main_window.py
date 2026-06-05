"""Main desktop window for PDF Document Enhancement."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QThread, QUrl
from PySide6.QtGui import QDesktopServices, QDragEnterEvent, QDropEvent, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QSpinBox,
    QTabWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from gui.preferences import AppPreferences
from gui.styles import stylesheet_for_theme
from gui.widgets.options_panel import OptionsPanel
from gui.widgets.preview import ComparisonPreview
from gui.widgets.report_viewer import ReportViewer
from gui.worker import (
    DocumentEnhancementWorker,
    ProcessingRequest,
    ProcessingSummary,
)
from project_paths import (
    get_default_output_dir,
    get_poppler_path,
    get_reports_dir,
    get_writable_root,
    is_valid_poppler_path,
    resolve_poppler_path,
)


class MainWindow(QMainWindow):
    """Commercial-style desktop shell for the document enhancement pipeline."""

    def __init__(self, preferences: AppPreferences, project_root: Path) -> None:
        super().__init__()
        self.preferences = preferences
        self.project_root = project_root
        self.worker_thread: QThread | None = None
        self.worker: DocumentEnhancementWorker | None = None
        self.summary: ProcessingSummary | None = None

        self.setAcceptDrops(True)
        self.setWindowTitle("PDF Document Enhancement")
        self.resize(preferences.window_width, preferences.window_height)

        icon_path = self.project_root / "assets" / "app_icon.svg"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        self._build_ui()
        self.apply_theme(preferences.theme)
        self._update_start_enabled()
        self.statusBar().showMessage("Ready")

    def _build_ui(self) -> None:
        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(self._build_header())

        self.tabs = QTabWidget()
        self.enhancement_tab = QWidget()
        self.report_viewer = ReportViewer()
        self.settings_tab = QWidget()
        self.tabs.addTab(self.enhancement_tab, "Enhancement")
        self.tabs.addTab(self.report_viewer, "Report Viewer")
        self.tabs.addTab(self.settings_tab, "Settings")
        root_layout.addWidget(self.tabs, 1)

        self._build_enhancement_tab()
        self._build_settings_tab()
        self.setCentralWidget(root)

    def _build_header(self) -> QWidget:
        header = QFrame()
        header.setObjectName("HeaderFrame")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(28, 18, 28, 18)

        title_block = QVBoxLayout()
        title = QLabel("PDF Document Enhancement")
        title.setObjectName("AppTitle")
        subtitle = QLabel(
            "Enhance low-quality scanned documents using Digital Image Processing"
        )
        subtitle.setObjectName("AppSubtitle")
        title_block.addWidget(title)
        title_block.addWidget(subtitle)

        self.light_button = QToolButton()
        self.light_button.setText("Light")
        self.light_button.setCheckable(True)
        self.light_button.clicked.connect(lambda _checked=False: self.apply_theme("light"))

        self.dark_button = QToolButton()
        self.dark_button.setText("Dark")
        self.dark_button.setCheckable(True)
        self.dark_button.clicked.connect(lambda _checked=False: self.apply_theme("dark"))

        settings_button = QPushButton("Settings")
        settings_button.clicked.connect(lambda _checked=False: self.open_settings())

        layout.addLayout(title_block, 1)
        layout.addWidget(self.light_button)
        layout.addWidget(self.dark_button)
        layout.addWidget(settings_button)
        return header

    def _build_enhancement_tab(self) -> None:
        tab_layout = QHBoxLayout(self.enhancement_tab)
        tab_layout.setContentsMargins(16, 16, 16, 16)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)

        controls = self._build_controls_panel()
        self.preview = ComparisonPreview()
        self.preview.clear()

        splitter.addWidget(controls)
        splitter.addWidget(self.preview)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([430, 980])

        tab_layout.addWidget(splitter)

    def _build_settings_tab(self) -> None:
        layout = QVBoxLayout(self.settings_tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("Application Settings")
        title.setStyleSheet("font-size: 18pt; font-weight: 700;")
        subtitle = QLabel(
            "Configure portable paths used by the document enhancement workflow."
        )
        subtitle.setObjectName("DropHint")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        paths_group = QGroupBox("Portable Paths")
        paths_layout = QGridLayout(paths_group)
        paths_layout.setHorizontalSpacing(12)
        paths_layout.setVerticalSpacing(10)

        self.settings_project_root_label = QLabel(str(self.project_root))
        self.settings_project_root_label.setWordWrap(True)
        self.settings_detected_poppler_label = QLabel()
        self.settings_detected_poppler_label.setWordWrap(True)
        self.settings_effective_poppler_label = QLabel()
        self.settings_effective_poppler_label.setWordWrap(True)

        self.settings_poppler_edit = QLineEdit(self.preferences.poppler_path)
        self.settings_poppler_edit.setPlaceholderText(
            "Leave empty to use project-local auto-detection"
        )
        poppler_browse = QPushButton("Browse")
        poppler_browse.clicked.connect(
            lambda _checked=False: self._browse_settings_folder(self.settings_poppler_edit)
        )

        self.settings_output_edit = QLineEdit(self.preferences.default_output_dir)
        output_browse = QPushButton("Browse")
        output_browse.clicked.connect(
            lambda _checked=False: self._browse_settings_folder(self.settings_output_edit)
        )

        self.settings_report_edit = QLineEdit(self.preferences.report_dir)
        report_browse = QPushButton("Browse")
        report_browse.clicked.connect(
            lambda _checked=False: self._browse_settings_folder(self.settings_report_edit)
        )

        self.settings_tesseract_edit = QLineEdit(self.preferences.tesseract_cmd)
        tesseract_browse = QPushButton("Browse")
        tesseract_browse.clicked.connect(
            lambda _checked=False: self._browse_settings_file(self.settings_tesseract_edit)
        )

        self.settings_dpi_spin = QSpinBox()
        self.settings_dpi_spin.setRange(72, 600)
        self.settings_dpi_spin.setValue(self.preferences.dpi)
        self.settings_dpi_spin.setSuffix(" DPI")

        row = 0
        paths_layout.addWidget(QLabel("Project root"), row, 0)
        paths_layout.addWidget(self.settings_project_root_label, row, 1, 1, 2)
        row += 1
        paths_layout.addWidget(QLabel("Detected Poppler"), row, 0)
        paths_layout.addWidget(self.settings_detected_poppler_label, row, 1, 1, 2)
        row += 1
        paths_layout.addWidget(QLabel("Effective Poppler"), row, 0)
        paths_layout.addWidget(self.settings_effective_poppler_label, row, 1, 1, 2)
        row += 1
        paths_layout.addWidget(QLabel("Manual Poppler bin"), row, 0)
        paths_layout.addWidget(self.settings_poppler_edit, row, 1)
        paths_layout.addWidget(poppler_browse, row, 2)
        row += 1
        paths_layout.addWidget(QLabel("Default output folder"), row, 0)
        paths_layout.addWidget(self.settings_output_edit, row, 1)
        paths_layout.addWidget(output_browse, row, 2)
        row += 1
        paths_layout.addWidget(QLabel("Reports folder"), row, 0)
        paths_layout.addWidget(self.settings_report_edit, row, 1)
        paths_layout.addWidget(report_browse, row, 2)
        row += 1
        paths_layout.addWidget(QLabel("Tesseract executable"), row, 0)
        paths_layout.addWidget(self.settings_tesseract_edit, row, 1)
        paths_layout.addWidget(tesseract_browse, row, 2)
        row += 1
        paths_layout.addWidget(QLabel("Rendering resolution"), row, 0)
        paths_layout.addWidget(self.settings_dpi_spin, row, 1)

        note = QLabel(
            "Project-local Poppler is searched at poppler/Library/bin and "
            "tools/poppler/Library/bin. The selected folder must contain "
            "pdfinfo.exe and pdftoppm.exe."
        )
        note.setObjectName("DropHint")
        note.setWordWrap(True)

        actions = QHBoxLayout()
        refresh_button = QPushButton("Refresh Detection")
        refresh_button.clicked.connect(lambda _checked=False: self.refresh_poppler_status())
        save_button = QPushButton("Save Settings")
        save_button.setObjectName("PrimaryButton")
        save_button.clicked.connect(lambda _checked=False: self.save_settings_page())
        actions.addStretch(1)
        actions.addWidget(refresh_button)
        actions.addWidget(save_button)

        layout.addWidget(paths_group)
        layout.addWidget(note)
        layout.addLayout(actions)
        layout.addStretch(1)
        self.refresh_poppler_status()

    def _build_controls_panel(self) -> QWidget:
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setMinimumWidth(390)
        scroll_area.setMaximumWidth(520)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(14)
        layout.setContentsMargins(12, 12, 12, 12)

        layout.addWidget(self._build_input_group())
        layout.addWidget(self._build_output_group())

        self.options_panel = OptionsPanel()
        self.options_panel.optionsChanged.connect(self._update_start_enabled)
        layout.addWidget(self.options_panel)

        self.start_button = QPushButton("Start Enhancement")
        self.start_button.setObjectName("PrimaryButton")
        self.start_button.setMinimumHeight(42)
        self.start_button.clicked.connect(lambda _checked=False: self.start_processing())
        layout.addWidget(self.start_button)

        layout.addWidget(self._build_progress_group())
        layout.addWidget(self._build_results_group())
        layout.addStretch(1)

        scroll_area.setWidget(content)
        return scroll_area

    def _build_input_group(self) -> QGroupBox:
        group = QGroupBox("Input PDF")
        layout = QVBoxLayout(group)

        row = QHBoxLayout()
        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("Select or drop a PDF file")
        self.input_edit.textChanged.connect(self._on_input_changed)
        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(lambda _checked=False: self.browse_input_pdf())

        row.addWidget(self.input_edit, 1)
        row.addWidget(browse_button)

        drop_hint = QLabel("Drag and drop a scanned PDF anywhere on this window.")
        drop_hint.setObjectName("DropHint")
        drop_hint.setWordWrap(True)

        layout.addLayout(row)
        layout.addWidget(drop_hint)
        return group

    def _build_output_group(self) -> QGroupBox:
        group = QGroupBox("Output")
        layout = QVBoxLayout(group)

        row = QHBoxLayout()
        self.output_edit = QLineEdit()
        self.output_edit.setPlaceholderText("Enhanced PDF output path")
        self.output_edit.textChanged.connect(lambda _text: self._update_start_enabled())
        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(lambda _checked=False: self.browse_output_folder())

        row.addWidget(self.output_edit, 1)
        row.addWidget(browse_button)

        helper = QLabel("Choose a folder; the enhanced PDF filename is suggested automatically.")
        helper.setObjectName("DropHint")
        helper.setWordWrap(True)

        layout.addLayout(row)
        layout.addWidget(helper)
        return group

    def _build_progress_group(self) -> QGroupBox:
        group = QGroupBox("Progress")
        layout = QVBoxLayout(group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        self.status_label = QLabel("Waiting for input PDF")
        self.status_label.setWordWrap(True)

        self.page_label = QLabel("Page: -")

        layout.addWidget(self.progress_bar)
        layout.addWidget(self.status_label)
        layout.addWidget(self.page_label)
        return group

    def _build_results_group(self) -> QGroupBox:
        group = QGroupBox("Results")
        layout = QVBoxLayout(group)

        grid = QGridLayout()
        self.pages_result_label = QLabel("-")
        self.time_result_label = QLabel("-")
        self.output_result_label = QLabel("-")
        self.output_result_label.setWordWrap(True)

        grid.addWidget(QLabel("Pages processed"), 0, 0)
        grid.addWidget(self.pages_result_label, 0, 1)
        grid.addWidget(QLabel("Processing time"), 1, 0)
        grid.addWidget(self.time_result_label, 1, 1)
        grid.addWidget(QLabel("Output file"), 2, 0)
        grid.addWidget(self.output_result_label, 2, 1)

        button_row = QHBoxLayout()
        self.open_pdf_button = QPushButton("Open Enhanced PDF")
        self.open_folder_button = QPushButton("Open Output Folder")
        self.open_report_button = QPushButton("Open Report")
        for button in (
            self.open_pdf_button,
            self.open_folder_button,
            self.open_report_button,
        ):
            button.setEnabled(False)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            button_row.addWidget(button)

        self.open_pdf_button.clicked.connect(lambda _checked=False: self.open_enhanced_pdf())
        self.open_folder_button.clicked.connect(lambda _checked=False: self.open_output_folder())
        self.open_report_button.clicked.connect(lambda _checked=False: self.open_report())

        layout.addLayout(grid)
        layout.addLayout(button_row)
        return group

    def apply_theme(self, theme: str) -> None:
        """Apply the selected application theme and persist it."""

        theme = "dark" if theme == "dark" else "light"
        QApplication.instance().setStyleSheet(stylesheet_for_theme(theme))
        self.preferences.theme = theme
        self.light_button.setChecked(theme == "light")
        self.dark_button.setChecked(theme == "dark")
        self.preferences.save()

    def open_settings(self) -> None:
        """Show the settings page."""

        self.refresh_poppler_status()
        self.tabs.setCurrentWidget(self.settings_tab)

    def _browse_settings_folder(self, line_edit: QLineEdit) -> None:
        initial = line_edit.text().strip() or str(get_writable_root())
        folder = QFileDialog.getExistingDirectory(self, "Select Folder", initial)
        if folder:
            line_edit.setText(folder)
            self.refresh_poppler_status()

    def _browse_settings_file(self, line_edit: QLineEdit) -> None:
        initial = line_edit.text().strip() or str(get_writable_root())
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Executable",
            initial,
            "Executables (*.exe);;All Files (*)",
        )
        if file_path:
            line_edit.setText(file_path)

    def refresh_poppler_status(self) -> None:
        """Refresh Poppler detection labels on the settings page."""

        project_detected = get_poppler_path()
        manual_path = self.settings_poppler_edit.text().strip() if hasattr(self, "settings_poppler_edit") else ""
        effective = resolve_poppler_path(manual_path or self.preferences.poppler_path)

        self.settings_detected_poppler_label.setText(
            str(project_detected) if project_detected else "Not found"
        )
        self.settings_effective_poppler_label.setText(
            str(effective) if effective else "Not configured"
        )

    def save_settings_page(self) -> None:
        """Validate and save settings page values."""

        manual_poppler = self.settings_poppler_edit.text().strip()
        if manual_poppler and not is_valid_poppler_path(manual_poppler):
            QMessageBox.warning(
                self,
                "Invalid Poppler Folder",
                (
                    "The selected Poppler folder is not valid.\n\n"
                    "Choose the bin folder that contains pdfinfo.exe and "
                    "pdftoppm.exe, or clear the field to use auto-detection."
                ),
            )
            return

        self.preferences.poppler_path = manual_poppler
        self.preferences.default_output_dir = (
            self.settings_output_edit.text().strip() or str(get_default_output_dir())
        )
        self.preferences.report_dir = (
            self.settings_report_edit.text().strip() or str(get_reports_dir())
        )
        self.preferences.tesseract_cmd = self.settings_tesseract_edit.text().strip()
        self.preferences.dpi = self.settings_dpi_spin.value()
        self.preferences.save()
        self.refresh_poppler_status()
        self._on_input_changed(self.input_edit.text())
        self.statusBar().showMessage("Settings saved", 3000)

    def browse_input_pdf(self) -> None:
        """Browse for an input PDF."""

        initial_dir = self.preferences.last_input_dir or str(Path.home())
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Input PDF",
            initial_dir,
            "PDF Documents (*.pdf)",
        )
        if path:
            self.set_input_pdf(Path(path))

    def browse_output_folder(self) -> None:
        """Select output folder and auto-suggest the enhanced PDF filename."""

        initial_dir = (
            self.preferences.last_output_dir
            or self.preferences.default_output_dir
            or str(get_default_output_dir())
        )
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Output Folder",
            initial_dir,
        )
        if not folder:
            return

        input_path = Path(self.input_edit.text().strip())
        stem = input_path.stem if input_path.name else "enhanced_document"
        output_path = Path(folder) / f"{stem}_enhanced.pdf"
        self.output_edit.setText(str(output_path))
        self.preferences.last_output_dir = folder
        self.preferences.save()

    def set_input_pdf(self, path: Path) -> None:
        """Set the input PDF path from file dialog or drag-and-drop."""

        self.input_edit.setText(str(path))
        if path.parent.exists():
            self.preferences.last_input_dir = str(path.parent)
            self.preferences.save()
        self._suggest_output_path(path, force=True)
        self.preview.clear()
        self.report_viewer.clear()

    def _on_input_changed(self, text: str) -> None:
        path = Path(text.strip()) if text.strip() else None
        if path is not None and path.exists() and path.suffix.lower() == ".pdf":
            self._suggest_output_path(path)
        self._update_start_enabled()

    def _suggest_output_path(self, input_path: Path, force: bool = False) -> None:
        if self.output_edit.text().strip() and not force:
            current = Path(self.output_edit.text().strip())
            if current.name and current.parent.exists():
                return

        output_folder = (
            Path(self.preferences.default_output_dir)
            if self.preferences.default_output_dir
            else get_default_output_dir()
        )
        if not output_folder.is_absolute():
            output_folder = get_writable_root() / output_folder
        suggested = output_folder / f"{input_path.stem}_enhanced.pdf"
        self.output_edit.setText(str(suggested))

    def _update_start_enabled(self) -> None:
        input_text = self.input_edit.text().strip()
        output_text = self.output_edit.text().strip()
        input_ok = bool(input_text) and Path(input_text).exists() and Path(input_text).suffix.lower() == ".pdf"
        output_ok = bool(output_text) and Path(output_text).suffix.lower() == ".pdf"
        processing = self.worker_thread is not None
        self.start_button.setEnabled(input_ok and output_ok and not processing)

    def _validate_paths(self) -> tuple[Path, Path] | None:
        input_text = self.input_edit.text().strip()
        output_text = self.output_edit.text().strip()
        if not input_text:
            QMessageBox.warning(self, "Input Required", "Select an input PDF file.")
            return None

        input_pdf = Path(input_text)
        if not input_pdf.exists() or input_pdf.suffix.lower() != ".pdf":
            QMessageBox.warning(self, "Invalid Input", "The input file must be an existing PDF.")
            return None

        if not output_text:
            QMessageBox.warning(self, "Output Required", "Select an output PDF path.")
            return None

        output_pdf = Path(output_text)
        if output_pdf.suffix.lower() != ".pdf":
            QMessageBox.warning(self, "Invalid Output", "The output file must end with .pdf.")
            return None

        try:
            output_pdf.parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.critical(self, "Output Error", f"Could not create output folder:\n{exc}")
            return None

        return input_pdf, output_pdf

    def start_processing(self) -> None:
        """Start document enhancement in a background thread."""

        paths = self._validate_paths()
        if paths is None:
            return

        input_pdf, output_pdf = paths
        report_dir = self._resolved_report_dir(output_pdf)
        pages_dir = output_pdf.parent / f"{output_pdf.stem}_pages"
        poppler_path = self._resolve_poppler_or_prompt()
        if poppler_path is None:
            return

        config = self.options_panel.build_config(
            dpi=self.preferences.dpi,
            poppler_path=str(poppler_path),
            report_dir=report_dir,
        )

        self.preferences.last_input_dir = str(input_pdf.parent)
        self.preferences.last_output_dir = str(output_pdf.parent)
        self.preferences.save()

        request = ProcessingRequest(
            input_pdf=input_pdf,
            output_pdf=output_pdf,
            pages_dir=pages_dir,
            report_dir=report_dir,
            config=config,
            run_ocr=self.options_panel.ocr_enabled(),
            comparison_report=self.options_panel.comparison_report_enabled(),
            tesseract_cmd=self.preferences.tesseract_cmd,
        )

        self.summary = None
        self.progress_bar.setValue(0)
        self.page_label.setText("Page: -")
        self.status_label.setText("Starting enhancement...")
        self.preview.clear()
        self.report_viewer.clear()
        self._set_results_enabled(False)
        self._set_processing_state(True)

        self.worker_thread = QThread(self)
        self.worker = DocumentEnhancementWorker(request)
        self.worker.moveToThread(self.worker_thread)

        self.worker_thread.started.connect(self.worker.run)
        self.worker.progressChanged.connect(self.progress_bar.setValue)
        self.worker.statusChanged.connect(self._set_status)
        self.worker.pageChanged.connect(self._set_page_status)
        self.worker.previewReady.connect(self._set_preview_images)
        self.worker.reportPageReady.connect(self.report_viewer.add_page)
        self.worker.finished.connect(self._processing_finished)
        self.worker.failed.connect(self._processing_failed)
        self.worker.finished.connect(lambda _summary: self.worker_thread.quit())
        self.worker.failed.connect(lambda _title, _message: self.worker_thread.quit())
        self.worker_thread.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self._thread_finished)
        self.worker_thread.start()

    def _resolved_report_dir(self, output_pdf: Path) -> Path:
        report_dir = Path(self.preferences.report_dir) if self.preferences.report_dir else get_reports_dir()
        if not report_dir.is_absolute():
            report_dir = get_writable_root() / report_dir
        return report_dir

    def _resolve_poppler_or_prompt(self) -> Path | None:
        """Resolve Poppler using preferences, auto-detection, or a browse prompt."""

        resolved = resolve_poppler_path(self.preferences.poppler_path)
        if resolved is not None:
            self.preferences.poppler_path = str(resolved)
            self.preferences.save()
            if hasattr(self, "settings_poppler_edit"):
                self.settings_poppler_edit.setText(str(resolved))
                self.refresh_poppler_status()
            return resolved

        QMessageBox.warning(
            self,
            "Poppler Required",
            (
                "Poppler could not be found.\n\n"
                "Place Poppler at poppler/Library/bin or "
                "tools/poppler/Library/bin relative to the application root, "
                "or browse for the Poppler bin folder now.\n\n"
                "The folder must contain pdfinfo.exe and pdftoppm.exe."
            ),
        )
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Poppler bin folder",
            str(get_writable_root()),
        )
        if not folder:
            self.tabs.setCurrentWidget(self.settings_tab)
            self.refresh_poppler_status()
            return None

        if not is_valid_poppler_path(folder):
            QMessageBox.critical(
                self,
                "Invalid Poppler Folder",
                (
                    "The selected folder does not contain pdfinfo.exe and "
                    "pdftoppm.exe. Please select the Poppler Library/bin folder."
                ),
            )
            self.tabs.setCurrentWidget(self.settings_tab)
            self.settings_poppler_edit.setText(folder)
            self.refresh_poppler_status()
            return None

        resolved_folder = Path(folder).resolve()
        self.preferences.poppler_path = str(resolved_folder)
        self.preferences.save()
        self.settings_poppler_edit.setText(str(resolved_folder))
        self.refresh_poppler_status()
        return resolved_folder

    def _set_status(self, message: str) -> None:
        self.status_label.setText(message)
        self.statusBar().showMessage(message)

    def _set_page_status(self, page: int, total: int) -> None:
        self.page_label.setText(f"Page: {page} of {total}")

    def _set_preview_images(self, page_number: int, original_path: str, enhanced_path: str) -> None:
        self.preview.set_images(original_path, enhanced_path)
        self.tabs.setCurrentWidget(self.enhancement_tab)

    def _processing_finished(self, summary: ProcessingSummary) -> None:
        self.summary = summary
        self.pages_result_label.setText(str(summary.pages_processed))
        self.time_result_label.setText(f"{summary.elapsed_seconds:.2f} seconds")
        self.output_result_label.setText(str(summary.output_pdf))
        self._set_results_enabled(True)
        QMessageBox.information(
            self,
            "Enhancement Complete",
            (
                "The enhanced document was generated successfully.\n\n"
                f"Output:\n{summary.output_pdf}"
            ),
        )

    def _processing_failed(self, title: str, message: str) -> None:
        QMessageBox.critical(self, title, message)
        self.status_label.setText("Processing failed")
        self.statusBar().showMessage("Processing failed")

    def _thread_finished(self) -> None:
        self.worker_thread = None
        self.worker = None
        self._set_processing_state(False)
        self._update_start_enabled()

    def _set_processing_state(self, processing: bool) -> None:
        self.input_edit.setEnabled(not processing)
        self.output_edit.setEnabled(not processing)
        self.options_panel.setEnabled(not processing)
        self.start_button.setEnabled(not processing)
        if processing:
            self.start_button.setText("Processing...")
        else:
            self.start_button.setText("Start Enhancement")

    def _set_results_enabled(self, enabled: bool) -> None:
        self.open_pdf_button.setEnabled(enabled)
        self.open_folder_button.setEnabled(enabled)
        self.open_report_button.setEnabled(enabled)

    def open_enhanced_pdf(self) -> None:
        if self.summary is not None:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.summary.output_pdf)))

    def open_output_folder(self) -> None:
        if self.summary is not None:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.summary.output_folder)))

    def open_report(self) -> None:
        if self.summary is not None:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.summary.report_markdown)))

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:  # noqa: N802 - Qt override.
        if self._event_has_pdf(event):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event: QDropEvent) -> None:  # noqa: N802 - Qt override.
        urls = event.mimeData().urls()
        for url in urls:
            path = Path(url.toLocalFile())
            if path.suffix.lower() == ".pdf":
                self.set_input_pdf(path)
                event.acceptProposedAction()
                return
        event.ignore()

    def _event_has_pdf(self, event: QDragEnterEvent | QDropEvent) -> bool:
        return any(
            url.isLocalFile() and Path(url.toLocalFile()).suffix.lower() == ".pdf"
            for url in event.mimeData().urls()
        )

    def closeEvent(self, event) -> None:  # noqa: N802 - Qt override.
        self.preferences.window_width = self.width()
        self.preferences.window_height = self.height()
        self.preferences.save()
        super().closeEvent(event)
