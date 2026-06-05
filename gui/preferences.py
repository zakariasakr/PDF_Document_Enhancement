"""Persistent user preferences for the desktop application."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from project_paths import get_default_output_dir, get_reports_dir

try:
    from PySide6.QtCore import QStandardPaths
except ImportError:  # Allows static analysis without PySide6 installed.
    QStandardPaths = None  # type: ignore[assignment]


APP_NAME = "PDF Document Enhancement"


@dataclass(slots=True)
class AppPreferences:
    """User-editable desktop application settings."""

    theme: str = "light"
    dpi: int = 300
    default_output_dir: str = field(
        default_factory=lambda: str(get_default_output_dir())
    )
    last_input_dir: str = ""
    last_output_dir: str = ""
    report_dir: str = field(default_factory=lambda: str(get_reports_dir()))
    poppler_path: str = ""
    tesseract_cmd: str = ""
    window_width: int = 1440
    window_height: int = 900

    @classmethod
    def load(cls) -> "AppPreferences":
        """Load preferences from JSON, returning defaults when absent."""

        path = preferences_path()
        if not path.exists():
            return cls()

        try:
            raw_data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return cls()

        allowed_fields = set(cls.__dataclass_fields__)
        values: dict[str, Any] = {
            key: value for key, value in raw_data.items() if key in allowed_fields
        }
        return cls(**values)

    def save(self) -> None:
        """Persist preferences to JSON."""

        path = preferences_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(asdict(self), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )


def preferences_path() -> Path:
    """Return the platform-appropriate preferences JSON path."""

    if QStandardPaths is not None:
        location = QStandardPaths.writableLocation(QStandardPaths.AppConfigLocation)
        if location:
            return Path(location) / "preferences.json"

    return Path.home() / ".pdf_document_enhancement" / "preferences.json"
