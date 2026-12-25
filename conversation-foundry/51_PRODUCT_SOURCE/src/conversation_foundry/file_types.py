"""Deterministic file type/category detection with content signatures first."""

from __future__ import annotations

import mimetypes
from pathlib import Path
import zipfile

from .asset_models import AssetTypeInfo

_TEXT_EXTS = {".txt", ".log", ".rst"}
_MARKDOWN_EXTS = {".md", ".markdown", ".mdown", ".mkd"}
_SOURCE_EXTS = {
    ".py", ".pyi", ".rs", ".js", ".jsx", ".ts", ".tsx", ".c", ".h", ".cpp", ".cc",
    ".cxx", ".hpp", ".java", ".kt", ".kts", ".go", ".rb", ".php", ".swift", ".scala",
    ".sh", ".bash", ".zsh", ".fish", ".ps1", ".sql", ".toml", ".ini", ".cfg", ".conf",
    ".dockerfile", ".gradle", ".cmake", ".lua", ".pl", ".r", ".dart", ".vue", ".svelte",
}
_DATA_EXTS = {".json", ".jsonl", ".csv", ".tsv", ".yaml", ".yml", ".xml"}
_DOCUMENT_EXTS = {".html", ".htm", ".rtf", ".docx", ".odt"}
_SPREADSHEET_EXTS = {".xlsx", ".xls", ".ods"}
_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".svg", ".heic", ".heif"}
_AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus"}
_VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi"}
_ARCHIVE_EXTS = {".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar"}


def _epub_signature(path: Path) -> bool:
    try:
        if not zipfile.is_zipfile(path):
            return False
        with zipfile.ZipFile(path) as archive:
            try:
                info = archive.getinfo("mimetype")
                if info.file_size > 1024:
                    return False
                return archive.read(info) == b"application/epub+zip"
            except KeyError:
                return False
    except OSError:
        return False


def detect_file_type(path: Path) -> AssetTypeInfo:
    path = Path(path)
    with path.open("rb") as handle:
        head = handle.read(64)

    suffix = path.suffix.lower()
    if head.startswith(b"%PDF-"):
        return AssetTypeInfo("application/pdf", "pdf", "signature")
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return AssetTypeInfo("image/png", "image", "signature")
    if head.startswith(b"\xff\xd8\xff"):
        return AssetTypeInfo("image/jpeg", "image", "signature")
    if head[:6] in {b"GIF87a", b"GIF89a"}:
        return AssetTypeInfo("image/gif", "image", "signature")
    if head.startswith(b"RIFF") and head[8:12] == b"WAVE":
        return AssetTypeInfo("audio/wav", "audio", "signature")
    if head.startswith(b"fLaC"):
        return AssetTypeInfo("audio/flac", "audio", "signature")
    if head.startswith(b"ID3"):
        return AssetTypeInfo("audio/mpeg", "audio", "signature")
    if len(head) >= 12 and head[4:8] == b"ftyp":
        media = "video/quicktime" if b"qt  " in head[:32] else "video/mp4"
        return AssetTypeInfo(media, "video", "signature")
    if _epub_signature(path):
        return AssetTypeInfo("application/epub+zip", "epub", "signature")

    guessed, _ = mimetypes.guess_type(path.name)
    media = guessed or "application/octet-stream"
    if suffix in _TEXT_EXTS:
        return AssetTypeInfo(media if media.startswith("text/") else "text/plain", "text", "extension")
    if suffix in _MARKDOWN_EXTS:
        return AssetTypeInfo("text/markdown", "markdown", "extension")
    if suffix in _SOURCE_EXTS or path.name.lower() in {"dockerfile", "makefile", "cmakelists.txt"}:
        return AssetTypeInfo(media if media.startswith("text/") else "text/plain", "source_code", "extension")
    if suffix in _DATA_EXTS:
        return AssetTypeInfo(media, "data", "extension")
    if suffix == ".pdf":
        return AssetTypeInfo("application/pdf", "pdf", "extension")
    if suffix == ".epub":
        return AssetTypeInfo("application/epub+zip", "epub", "extension")
    if suffix in _SPREADSHEET_EXTS:
        return AssetTypeInfo(media, "spreadsheet", "extension")
    if suffix in _DOCUMENT_EXTS:
        return AssetTypeInfo(media, "document", "extension")
    if suffix in _IMAGE_EXTS:
        return AssetTypeInfo(media, "image", "extension")
    if suffix in _AUDIO_EXTS:
        return AssetTypeInfo(media, "audio", "extension")
    if suffix in _VIDEO_EXTS:
        return AssetTypeInfo(media, "video", "extension")
    if suffix in _ARCHIVE_EXTS or head.startswith(b"PK\x03\x04"):
        return AssetTypeInfo(media, "archive", "extension_or_signature")
    if media.startswith("text/"):
        return AssetTypeInfo(media, "text", "mimetype")
    return AssetTypeInfo(media, "unknown", "fallback")
