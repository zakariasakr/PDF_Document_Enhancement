"""Preview widgets for original and enhanced pages."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class ZoomableImageView(QScrollArea):
    """A scrollable image view with zoom and fit-to-window support."""

    def __init__(self, title: str, parent=None) -> None:
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._pixmap: QPixmap | None = None
        self._scale_factor = 1.0
        self._fit_to_window = True

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title_label = QLabel(title)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("font-weight: 700;")

        self.image_label = QLabel("Select a PDF and start enhancement")
        self.image_label.setObjectName("DropHint")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumSize(QSize(320, 420))
        self.image_label.setScaledContents(False)

        layout.addWidget(self.title_label)
        layout.addWidget(self.image_label, 1)
        self.setWidget(container)

    def set_image(self, image_path: str | Path) -> None:
        """Load and display an image from disk."""

        pixmap = QPixmap(str(image_path))
        if pixmap.isNull():
            self.clear("Unable to load preview image")
            return

        self._pixmap = pixmap
        self._scale_factor = 1.0
        self._fit_to_window = True
        self._refresh()

    def clear(self, message: str = "Preview will appear here") -> None:
        """Clear the preview."""

        self._pixmap = None
        self.image_label.setPixmap(QPixmap())
        self.image_label.setText(message)

    def zoom_in(self) -> None:
        """Zoom the image in."""

        if self._pixmap is None:
            return
        self._fit_to_window = False
        self._scale_factor = min(self._scale_factor * 1.2, 5.0)
        self._refresh()

    def zoom_out(self) -> None:
        """Zoom the image out."""

        if self._pixmap is None:
            return
        self._fit_to_window = False
        self._scale_factor = max(self._scale_factor / 1.2, 0.15)
        self._refresh()

    def fit_to_window(self) -> None:
        """Fit the image to the available viewport."""

        if self._pixmap is None:
            return
        self._fit_to_window = True
        self._refresh()

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt override name.
        super().resizeEvent(event)
        if self._fit_to_window and self._pixmap is not None:
            self._refresh()

    def _refresh(self) -> None:
        if self._pixmap is None:
            return

        self.image_label.setText("")
        if self._fit_to_window:
            available = self.viewport().size() - QSize(42, 78)
            available.setWidth(max(available.width(), 120))
            available.setHeight(max(available.height(), 120))
            scaled = self._pixmap.scaled(
                available,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        else:
            scaled = self._pixmap.scaled(
                self._pixmap.size() * self._scale_factor,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

        self.image_label.setPixmap(scaled)
        self.image_label.adjustSize()


class ComparisonPreview(QWidget):
    """Side-by-side original/enhanced preview panel."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        toolbar = QHBoxLayout()
        toolbar.addStretch(1)
        self.zoom_in_button = QPushButton("Zoom In")
        self.zoom_out_button = QPushButton("Zoom Out")
        self.fit_button = QPushButton("Fit to Window")
        toolbar.addWidget(self.zoom_in_button)
        toolbar.addWidget(self.zoom_out_button)
        toolbar.addWidget(self.fit_button)

        frame = QFrame()
        frame.setObjectName("PanelFrame")
        frame_layout = QHBoxLayout(frame)
        frame_layout.setSpacing(12)

        self.original_view = ZoomableImageView("Original Page")
        self.enhanced_view = ZoomableImageView("Enhanced Page")
        frame_layout.addWidget(self.original_view, 1)
        frame_layout.addWidget(self.enhanced_view, 1)

        layout.addLayout(toolbar)
        layout.addWidget(frame, 1)

        self.zoom_in_button.clicked.connect(lambda _checked=False: self.zoom_in())
        self.zoom_out_button.clicked.connect(lambda _checked=False: self.zoom_out())
        self.fit_button.clicked.connect(lambda _checked=False: self.fit_to_window())

    def set_images(self, original_path: str | Path, enhanced_path: str | Path) -> None:
        """Display original and enhanced preview images."""

        self.original_view.set_image(original_path)
        self.enhanced_view.set_image(enhanced_path)

    def clear(self) -> None:
        """Clear both preview panes."""

        self.original_view.clear("Drop a PDF here or select one from the left")
        self.enhanced_view.clear("Enhanced preview will appear during processing")

    def zoom_in(self) -> None:
        self.original_view.zoom_in()
        self.enhanced_view.zoom_in()

    def zoom_out(self) -> None:
        self.original_view.zoom_out()
        self.enhanced_view.zoom_out()

    def fit_to_window(self) -> None:
        self.original_view.fit_to_window()
        self.enhanced_view.fit_to_window()
