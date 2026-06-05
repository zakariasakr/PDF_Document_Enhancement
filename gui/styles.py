"""Qt style sheets for the desktop application."""

from __future__ import annotations


LIGHT_THEME = """
* {
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    font-size: 10pt;
}
QMainWindow, QWidget {
    background: #f5f7fb;
    color: #18202f;
}
QFrame#HeaderFrame {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ffffff, stop:1 #eef4ff);
    border-bottom: 1px solid #dbe3f1;
}
QLabel#AppTitle {
    color: #111827;
    font-size: 24pt;
    font-weight: 700;
}
QLabel#AppSubtitle {
    color: #526173;
    font-size: 11pt;
}
QGroupBox {
    background: #ffffff;
    border: 1px solid #dde5f0;
    border-radius: 10px;
    margin-top: 18px;
    padding: 14px 12px 12px 12px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 8px;
    color: #334155;
}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 8px 10px;
    selection-background-color: #2563eb;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 1px solid #2563eb;
}
QPushButton {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 8px 14px;
    color: #1f2937;
}
QPushButton:hover {
    background: #f1f5f9;
    border-color: #94a3b8;
}
QPushButton:pressed {
    background: #e2e8f0;
}
QPushButton:disabled {
    background: #edf1f7;
    color: #94a3b8;
    border-color: #dbe3ec;
}
QPushButton#PrimaryButton {
    background: #2563eb;
    border: 1px solid #1d4ed8;
    color: #ffffff;
    font-weight: 700;
}
QPushButton#PrimaryButton:hover {
    background: #1d4ed8;
}
QPushButton#DangerButton {
    color: #b91c1c;
    border-color: #fecaca;
}
QToolButton {
    background: #ffffff;
    border: 1px solid #d5deea;
    border-radius: 8px;
    padding: 7px 10px;
}
QToolButton:checked {
    background: #dbeafe;
    color: #1d4ed8;
    border-color: #93c5fd;
}
QCheckBox, QRadioButton {
    spacing: 8px;
}
QCheckBox::indicator, QRadioButton::indicator {
    width: 16px;
    height: 16px;
}
QSlider::groove:horizontal {
    border: 0;
    height: 6px;
    background: #dbe3f0;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #2563eb;
    width: 18px;
    height: 18px;
    margin: -6px 0;
    border-radius: 9px;
}
QProgressBar {
    background: #e8eef7;
    border: 1px solid #d5deea;
    border-radius: 8px;
    height: 18px;
    text-align: center;
    color: #334155;
}
QProgressBar::chunk {
    background: #2563eb;
    border-radius: 7px;
}
QTabWidget::pane {
    border: 1px solid #dbe3f1;
    border-radius: 10px;
    background: #ffffff;
}
QTabBar::tab {
    background: #edf2f7;
    border: 1px solid #dbe3f1;
    padding: 10px 18px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}
QTabBar::tab:selected {
    background: #ffffff;
    color: #1d4ed8;
    font-weight: 700;
}
QScrollArea, QGraphicsView {
    background: #f8fafc;
    border: 1px solid #dbe3f1;
    border-radius: 10px;
}
QLabel#DropHint {
    color: #64748b;
    font-size: 12pt;
}
QFrame#PanelFrame {
    background: #ffffff;
    border: 1px solid #dbe3f1;
    border-radius: 12px;
}
QStatusBar {
    background: #ffffff;
    color: #475569;
    border-top: 1px solid #dbe3f1;
}
"""


DARK_THEME = """
* {
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    font-size: 10pt;
}
QMainWindow, QWidget {
    background: #101722;
    color: #e5edf7;
}
QFrame#HeaderFrame {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #151f2d, stop:1 #0f253d);
    border-bottom: 1px solid #263548;
}
QLabel#AppTitle {
    color: #f8fafc;
    font-size: 24pt;
    font-weight: 700;
}
QLabel#AppSubtitle {
    color: #a8b6c8;
    font-size: 11pt;
}
QGroupBox {
    background: #151f2d;
    border: 1px solid #2b3b50;
    border-radius: 10px;
    margin-top: 18px;
    padding: 14px 12px 12px 12px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 8px;
    color: #d9e5f2;
}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background: #0f1724;
    border: 1px solid #34445a;
    border-radius: 8px;
    padding: 8px 10px;
    color: #e5edf7;
    selection-background-color: #3b82f6;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 1px solid #60a5fa;
}
QPushButton {
    background: #172235;
    border: 1px solid #34445a;
    border-radius: 8px;
    padding: 8px 14px;
    color: #e5edf7;
}
QPushButton:hover {
    background: #1f2d44;
    border-color: #4b617c;
}
QPushButton:pressed {
    background: #263548;
}
QPushButton:disabled {
    background: #172031;
    color: #64748b;
    border-color: #263548;
}
QPushButton#PrimaryButton {
    background: #3b82f6;
    border: 1px solid #2563eb;
    color: #ffffff;
    font-weight: 700;
}
QPushButton#PrimaryButton:hover {
    background: #2563eb;
}
QPushButton#DangerButton {
    color: #fca5a5;
    border-color: #7f1d1d;
}
QToolButton {
    background: #172235;
    border: 1px solid #34445a;
    border-radius: 8px;
    padding: 7px 10px;
    color: #e5edf7;
}
QToolButton:checked {
    background: #1e3a5f;
    color: #bfdbfe;
    border-color: #3b82f6;
}
QCheckBox, QRadioButton {
    spacing: 8px;
}
QSlider::groove:horizontal {
    border: 0;
    height: 6px;
    background: #34445a;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #60a5fa;
    width: 18px;
    height: 18px;
    margin: -6px 0;
    border-radius: 9px;
}
QProgressBar {
    background: #172235;
    border: 1px solid #34445a;
    border-radius: 8px;
    height: 18px;
    text-align: center;
    color: #dbeafe;
}
QProgressBar::chunk {
    background: #3b82f6;
    border-radius: 7px;
}
QTabWidget::pane {
    border: 1px solid #2b3b50;
    border-radius: 10px;
    background: #151f2d;
}
QTabBar::tab {
    background: #111a29;
    border: 1px solid #2b3b50;
    padding: 10px 18px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}
QTabBar::tab:selected {
    background: #151f2d;
    color: #93c5fd;
    font-weight: 700;
}
QScrollArea, QGraphicsView {
    background: #0f1724;
    border: 1px solid #2b3b50;
    border-radius: 10px;
}
QLabel#DropHint {
    color: #94a3b8;
    font-size: 12pt;
}
QFrame#PanelFrame {
    background: #151f2d;
    border: 1px solid #2b3b50;
    border-radius: 12px;
}
QStatusBar {
    background: #151f2d;
    color: #a8b6c8;
    border-top: 1px solid #2b3b50;
}
"""


def stylesheet_for_theme(theme: str) -> str:
    """Return the Qt stylesheet for the selected theme."""

    return DARK_THEME if theme == "dark" else LIGHT_THEME
