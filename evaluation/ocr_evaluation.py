"""Optional OCR evaluation using pytesseract."""

from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path

import pytesseract
from pytesseract import Output


@dataclass(slots=True, frozen=True)
class OcrResult:
    """OCR result and optional accuracy score."""

    text: str
    average_confidence: float | None
    accuracy_percent: float | None
    available: bool
    error: str | None = None


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def ocr_accuracy_percent(recognized_text: str, ground_truth_text: str) -> float:
    """Compute text similarity to ground truth as a percentage."""

    recognized = _normalize_text(recognized_text)
    ground_truth = _normalize_text(ground_truth_text)
    if not ground_truth:
        return 0.0
    return SequenceMatcher(None, recognized, ground_truth).ratio() * 100.0


def _average_confidence(image_path: Path, lang: str) -> float | None:
    data = pytesseract.image_to_data(
        str(image_path),
        lang=lang,
        output_type=Output.DICT,
    )
    confidences: list[float] = []
    for raw_confidence in data.get("conf", []):
        try:
            confidence = float(raw_confidence)
        except (TypeError, ValueError):
            continue
        if confidence >= 0:
            confidences.append(confidence)

    if not confidences:
        return None
    return sum(confidences) / len(confidences)


def evaluate_ocr(
    image_path: str | Path,
    lang: str = "eng",
    ground_truth_text: str | None = None,
) -> OcrResult:
    """Run OCR and return recognized text, confidence, and optional accuracy."""

    path = Path(image_path)
    try:
        text = pytesseract.image_to_string(str(path), lang=lang)
        confidence = _average_confidence(path, lang)
    except pytesseract.TesseractNotFoundError as exc:
        return OcrResult(
            text="",
            average_confidence=None,
            accuracy_percent=None,
            available=False,
            error=(
                "Tesseract executable was not found. Install Tesseract OCR "
                "or add it to PATH to enable OCR evaluation."
            ),
        )
    except pytesseract.TesseractError as exc:
        return OcrResult(
            text="",
            average_confidence=None,
            accuracy_percent=None,
            available=False,
            error=str(exc),
        )

    accuracy = (
        ocr_accuracy_percent(text, ground_truth_text)
        if ground_truth_text is not None
        else None
    )
    return OcrResult(
        text=text,
        average_confidence=confidence,
        accuracy_percent=accuracy,
        available=True,
        error=None,
    )
