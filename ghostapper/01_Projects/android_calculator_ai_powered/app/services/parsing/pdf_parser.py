from __future__ import annotations

import subprocess
from pathlib import Path


class PdfTextError(RuntimeError):
    pass


def extract_pdf_text(path: Path) -> str:
    if not path.exists():
        raise PdfTextError(f"PDF not found: {path}")
    try:
        result = subprocess.run(
            ["pdftotext", "-layout", str(path), "-"],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise PdfTextError("pdftotext is not installed. Install poppler-utils.") from exc
    except subprocess.CalledProcessError as exc:
        raise PdfTextError(f"pdftotext failed: {exc.stderr}") from exc
    if not result.stdout.strip():
        raise PdfTextError("pdftotext produced empty output.")
    return result.stdout
