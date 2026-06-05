"""Centralized portable path management for the application."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path


POPPLER_REQUIRED_EXECUTABLES = ("pdfinfo.exe", "pdftoppm.exe")


def get_project_root() -> Path:
    """Return the application resource root for source and PyInstaller builds."""

    bundled_root = getattr(sys, "_MEIPASS", None)
    if bundled_root:
        return Path(bundled_root).resolve()
    return Path(__file__).resolve().parent


def get_writable_root() -> Path:
    """Return a writable root for generated files."""

    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return get_project_root()


def is_valid_poppler_path(path: str | Path | None) -> bool:
    """Return True when a folder contains the required Poppler executables."""

    if path is None:
        return False

    candidate = Path(path).expanduser()
    if not candidate.exists() or not candidate.is_dir():
        return False

    return all((candidate / executable).exists() for executable in POPPLER_REQUIRED_EXECUTABLES)


def get_poppler_path() -> Path | None:
    """Auto-detect a project-local Poppler bin folder."""

    root = get_project_root()
    candidates = (
        root / "poppler" / "Library" / "bin",
        root / "tools" / "poppler" / "Library" / "bin",
    )

    for candidate in candidates:
        if is_valid_poppler_path(candidate):
            return candidate

    return None


def resolve_poppler_path(preferred_path: str | Path | None = None) -> Path | None:
    """Use a valid preference Poppler path, otherwise project-local detection."""

    if is_valid_poppler_path(preferred_path):
        return Path(preferred_path).expanduser().resolve()
    return get_poppler_path()


def get_reports_dir() -> Path:
    """Return the default reports directory."""

    path = get_writable_root() / "reports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_temp_dir() -> Path:
    """Return the default temporary working directory."""

    base_dir = get_writable_root() if get_writable_root().exists() else Path(tempfile.gettempdir())
    path = base_dir / "temp"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_default_output_dir() -> Path:
    """Return the default output directory for enhanced PDFs."""

    path = get_writable_root() / "output"
    path.mkdir(parents=True, exist_ok=True)
    return path
