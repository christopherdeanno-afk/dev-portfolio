"""Bounded deterministic text extraction for common local file types."""

from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import zipfile

MAX_TEXT_SOURCE_BYTES = 64 * 1024 * 1024
MAX_PDF_SOURCE_BYTES = 128 * 1024 * 1024
MAX_EPUB_ENTRIES = 5000
MAX_EPUB_MEMBER_BYTES = 32 * 1024 * 1024
MAX_EPUB_TOTAL_UNCOMPRESSED_BYTES = 256 * 1024 * 1024
MAX_PDF_PAGES = 5000

from .asset_models import AssetTypeInfo


@dataclass(frozen=True)
class ExtractionResult:
    state: str
    text: str
    extractor: str
    detail: str | None = None


class _TextHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.parts.append(data)

    def text(self) -> str:
        return "\n".join(part.strip() for part in self.parts if part.strip())


def _decode_text(data: bytes) -> str:
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    return data.decode("utf-8-sig")


def _html_text(data: bytes) -> str:
    parser = _TextHTMLParser()
    parser.feed(_decode_text(data))
    return parser.text()


def _xml_text(data: bytes) -> str:
    root = ET.fromstring(data)
    return "\n".join(text.strip() for text in root.itertext() if text and text.strip())


def _epub_text(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        if len(infos) > MAX_EPUB_ENTRIES:
            raise ValueError("EPUB entry-count limit exceeded")
        if any(info.file_size > MAX_EPUB_MEMBER_BYTES for info in infos):
            raise ValueError("EPUB member-size limit exceeded")
        if sum(info.file_size for info in infos) > MAX_EPUB_TOTAL_UNCOMPRESSED_BYTES:
            raise ValueError("EPUB uncompressed-size limit exceeded")
        mime_info = archive.getinfo("mimetype")
        if archive.read(mime_info) != b"application/epub+zip":
            raise ValueError("not an EPUB signature")
        container = ET.fromstring(archive.read("META-INF/container.xml"))
        rootfile = next(
            elem.attrib["full-path"]
            for elem in container.iter()
            if elem.tag.endswith("rootfile") and "full-path" in elem.attrib
        )
        opf = ET.fromstring(archive.read(rootfile))
        manifest: dict[str, tuple[str, str]] = {}
        spine: list[str] = []
        for elem in opf.iter():
            if elem.tag.endswith("item") and "id" in elem.attrib and "href" in elem.attrib:
                manifest[elem.attrib["id"]] = (elem.attrib["href"], elem.attrib.get("media-type", ""))
            elif elem.tag.endswith("itemref") and "idref" in elem.attrib:
                spine.append(elem.attrib["idref"])
        base = Path(rootfile).parent
        sections: list[str] = []
        for item_id in spine:
            item = manifest.get(item_id)
            if item is None:
                continue
            href, media = item
            if media not in {"application/xhtml+xml", "text/html"}:
                continue
            member = str((base / href).as_posix())
            sections.append(_html_text(archive.read(member)))
        return "\n\n".join(section for section in sections if section)


def _pdf_text(path: Path) -> ExtractionResult:
    try:
        from pypdf import PdfReader
    except ImportError:
        return ExtractionResult("extractor_unavailable", "", "pypdf", "pypdf dependency unavailable")
    try:
        reader = PdfReader(str(path))
        if len(reader.pages) > MAX_PDF_PAGES:
            return ExtractionResult("deferred_size_limit", "", "pypdf", "PDF page-count limit exceeded")
        text = "\n\n".join((page.extract_text() or "") for page in reader.pages)
        return ExtractionResult("extracted", text, "pypdf")
    except Exception as exc:  # pypdf raises several parser-specific exception classes
        return ExtractionResult("failed", "", "pypdf", f"{type(exc).__name__}: {exc}")


def extract_text(path: Path, info: AssetTypeInfo) -> ExtractionResult:
    path = Path(path)
    suffix = path.suffix.lower()
    size = path.stat().st_size
    if info.category in {"text", "markdown", "source_code", "data", "document"} and size > MAX_TEXT_SOURCE_BYTES:
        return ExtractionResult("deferred_size_limit", "", "none", "text extraction size limit exceeded")
    if info.category == "pdf" and size > MAX_PDF_SOURCE_BYTES:
        return ExtractionResult("deferred_size_limit", "", "pypdf", "PDF source-size limit exceeded")
    try:
        if info.category in {"text", "markdown", "source_code"}:
            return ExtractionResult("extracted", _decode_text(path.read_bytes()), "builtin_text")
        if info.category == "data":
            data = path.read_bytes()
            if suffix == ".xml":
                return ExtractionResult("extracted", _xml_text(data), "builtin_xml")
            return ExtractionResult("extracted", _decode_text(data), "builtin_text")
        if info.category == "document" and suffix in {".html", ".htm"}:
            return ExtractionResult("extracted", _html_text(path.read_bytes()), "builtin_html")
        if info.category == "epub":
            return ExtractionResult("extracted", _epub_text(path), "builtin_epub")
        if info.category == "pdf":
            return _pdf_text(path)
        return ExtractionResult("not_extractable", "", "none")
    except (UnicodeDecodeError, ET.ParseError, KeyError, StopIteration, zipfile.BadZipFile, ValueError, OSError) as exc:
        return ExtractionResult("failed", "", "builtin", f"{type(exc).__name__}: {exc}")
