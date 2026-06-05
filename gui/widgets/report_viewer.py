"""In-app report viewer widgets."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


def _scaled_image_label(image_path: str | Path, title: str) -> QWidget:
    container = QWidget()
    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    title_label = QLabel(title)
    title_label.setStyleSheet("font-weight: 700;")
    title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

    image_label = QLabel()
    image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    image_label.setMinimumSize(260, 320)
    pixmap = QPixmap(str(image_path))
    if pixmap.isNull():
        image_label.setText("Image unavailable")
    else:
        image_label.setPixmap(
            pixmap.scaled(
                360,
                460,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    layout.addWidget(title_label)
    layout.addWidget(image_label)
    return container


def _histogram_pixmap(image_path: str | Path, title: str) -> QWidget:
    container = QWidget()
    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)

    title_label = QLabel(title)
    title_label.setStyleSheet("font-weight: 700;")
    title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

    pixmap_label = QLabel()
    pixmap_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    pixmap_label.setPixmap(create_histogram_pixmap(image_path))

    layout.addWidget(title_label)
    layout.addWidget(pixmap_label)
    return container


def create_histogram_pixmap(
    image_path: str | Path,
    width: int = 360,
    height: int = 220,
) -> QPixmap:
    """Create a histogram chart pixmap for a grayscale image."""

    image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    pixmap = QPixmap(width, height)
    pixmap.fill(QColor("#ffffff"))

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
    painter.fillRect(0, 0, width, height, QColor("#ffffff"))

    if image is None:
        painter.setPen(QPen(QColor("#64748b")))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "Histogram unavailable")
        painter.end()
        return pixmap

    histogram, _ = np.histogram(image.ravel(), bins=256, range=(0, 255))
    max_value = max(int(histogram.max()), 1)
    left_margin = 34
    bottom_margin = 30
    top_margin = 16
    plot_width = width - left_margin - 14
    plot_height = height - top_margin - bottom_margin

    painter.setPen(QPen(QColor("#cbd5e1"), 1))
    painter.drawLine(left_margin, top_margin, left_margin, top_margin + plot_height)
    painter.drawLine(left_margin, top_margin + plot_height, width - 12, top_margin + plot_height)

    painter.setPen(QPen(QColor("#2563eb"), 1))
    for index, value in enumerate(histogram):
        x = left_margin + int(index / 255 * plot_width)
        bar_height = int(value / max_value * plot_height)
        y1 = top_margin + plot_height
        y2 = y1 - bar_height
        painter.drawLine(x, y1, x, y2)

    painter.setPen(QPen(QColor("#475569"), 1))
    painter.drawText(4, top_margin + 6, "Pixels")
    painter.drawText(left_margin, height - 8, "0")
    painter.drawText(width - 34, height - 8, "255")
    painter.end()
    return pixmap


class ReportViewer(QWidget):
    """Scrollable report viewer tab."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.content_layout.setSpacing(14)
        self.scroll_area.setWidget(self.content)

        self.empty_label = QLabel("Run an enhancement job to view per-page reports.")
        self.empty_label.setObjectName("DropHint")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_layout.addWidget(self.empty_label)

        layout = QVBoxLayout(self)
        layout.addWidget(self.scroll_area)

    def clear(self) -> None:
        """Remove all page report cards."""

        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        self.empty_label = QLabel("Run an enhancement job to view per-page reports.")
        self.empty_label.setObjectName("DropHint")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_layout.addWidget(self.empty_label)

    def add_page(
        self,
        page_number: int,
        original_path: str | Path,
        enhanced_path: str | Path,
    ) -> None:
        """Add one page comparison card."""

        if self.empty_label is not None:
            self.empty_label.deleteLater()
            self.empty_label = None  # type: ignore[assignment]

        card = QFrame()
        card.setObjectName("PanelFrame")
        card_layout = QVBoxLayout(card)

        heading = QLabel(f"Page {page_number:03d}")
        heading.setStyleSheet("font-size: 13pt; font-weight: 700;")
        card_layout.addWidget(heading)

        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(12)
        grid.addWidget(_scaled_image_label(original_path, "Original Image"), 0, 0)
        grid.addWidget(_scaled_image_label(enhanced_path, "Enhanced Image"), 0, 1)
        grid.addWidget(_histogram_pixmap(original_path, "Histogram Before Enhancement"), 1, 0)
        grid.addWidget(_histogram_pixmap(enhanced_path, "Histogram After Enhancement"), 1, 1)
        card_layout.addLayout(grid)

        self.content_layout.addWidget(card)
