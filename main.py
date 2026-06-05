"""Desktop launcher for PDF Document Enhancement."""

from __future__ import annotations

import logging
import sys

from project_paths import (
    get_poppler_path,
    get_project_root,
    get_reports_dir,
    get_temp_dir,
)


LOGGER = logging.getLogger(__name__)


def main() -> int:
    """Launch the PySide6 desktop application."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    project_root = get_project_root()
    detected_poppler = get_poppler_path()
    reports_dir = get_reports_dir()
    temp_dir = get_temp_dir()
    LOGGER.info("Project root: %s", project_root)
    LOGGER.info("Detected Poppler path: %s", detected_poppler or "not found")
    LOGGER.info("Reports directory: %s", reports_dir)
    LOGGER.info("Temporary working directory: %s", temp_dir)

    try:
        from PySide6.QtWidgets import QApplication
    except ImportError:
        print(
            "PySide6 is not installed. Install dependencies with:\n"
            "  pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1

    from gui.main_window import MainWindow
    from gui.preferences import AppPreferences

    app = QApplication(sys.argv)
    app.setApplicationName("PDF Document Enhancement")
    app.setOrganizationName("Digital Image Processing")

    preferences = AppPreferences.load()
    window = MainWindow(preferences, project_root)
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
