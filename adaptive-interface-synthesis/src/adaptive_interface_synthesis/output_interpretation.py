"""Bounded output interpretation for PASS 07 generated wrappers.

The interpreter never executes output files. It uses content signatures, suffixes, and
small bounded previews to choose a renderer while preserving an unknown-output fallback.
"""

from __future__ import annotations

import csv
import io
import json
import mimetypes
import re
from pathlib import Path
from typing import Any

_TRACEBACK = re.compile(r"Traceback \(most recent call last\):")
_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}
_AUDIO_SUFFIXES = {".wav", ".mp3", ".ogg", ".flac", ".m4a"}
_VIDEO_SUFFIXES = {".mp4", ".mkv", ".mov", ".webm", ".avi"}
_TEXT_SUFFIXES = {".txt", ".md", ".log", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".xml", ".html"}


def _bounded_bytes(path: Path, maximum: int) -> tuple[bytes, bool]:
    with path.open("rb") as handle:
        data = handle.read(maximum + 1)
    return data[:maximum], len(data) > maximum


def classify_text(text: str) -> dict[str, Any]:
    stripped = text.strip()
    if not stripped:
        return {"kind": "empty", "renderer": "empty_state", "summary": "No text output"}
    if _TRACEBACK.search(text):
        return {"kind": "traceback", "renderer": "traceback_viewer", "summary": "Python traceback detected"}
    try:
        parsed = json.loads(stripped)
    except json.JSONDecodeError:
        parsed = None
    if parsed is not None:
        return {
            "kind": "json",
            "renderer": "json_tree",
            "summary": f"JSON {type(parsed).__name__}",
            "preview": parsed,
        }
    lines = [line for line in stripped.splitlines() if line.strip()]
    if len(lines) > 1:
        parsed_lines: list[Any] = []
        try:
            parsed_lines = [json.loads(line) for line in lines]
        except json.JSONDecodeError:
            parsed_lines = []
        if parsed_lines:
            return {"kind": "json_lines", "renderer": "json_lines_table", "summary": f"{len(parsed_lines)} JSON records", "preview": parsed_lines[:50]}
    if len(lines) >= 2 and any(delimiter in lines[0] for delimiter in (",", "\t", ";")):
        for delimiter in (",", "\t", ";"):
            try:
                rows = list(csv.reader(io.StringIO(stripped), delimiter=delimiter))
            except csv.Error:
                continue
            widths = {len(row) for row in rows}
            if len(rows) >= 2 and len(widths) == 1 and next(iter(widths)) >= 2:
                return {
                    "kind": "table",
                    "renderer": "table_viewer",
                    "summary": f"{len(rows) - 1} rows × {len(rows[0])} columns",
                    "delimiter": delimiter,
                    "headers": rows[0],
                    "preview_rows": rows[1:51],
                }
    return {"kind": "plain_text", "renderer": "text_viewer", "summary": f"{len(lines)} text line(s)"}


def classify_file(path: Path, *, maximum_preview_bytes: int = 131_072) -> dict[str, Any]:
    suffix = path.suffix.lower()
    mime, _encoding = mimetypes.guess_type(path.name)
    stat = path.stat()
    base: dict[str, Any] = {
        "path": path.name,
        "suffix": suffix,
        "mime_type": mime or "application/octet-stream",
        "size_bytes": stat.st_size,
    }
    if suffix in _IMAGE_SUFFIXES:
        return {**base, "kind": "image", "renderer": "image_viewer"}
    if suffix in _AUDIO_SUFFIXES:
        return {**base, "kind": "audio", "renderer": "external_audio_player"}
    if suffix in _VIDEO_SUFFIXES:
        return {**base, "kind": "video", "renderer": "external_video_player"}
    if suffix == ".json":
        data, truncated = _bounded_bytes(path, maximum_preview_bytes)
        try:
            parsed = json.loads(data.decode("utf-8"))
            return {**base, "kind": "json", "renderer": "json_tree", "preview": parsed, "preview_truncated": truncated}
        except (UnicodeDecodeError, json.JSONDecodeError):
            return {**base, "kind": "unknown", "renderer": "file_metadata", "diagnostic": "JSON suffix but content did not parse within preview limit"}
    if suffix in {".csv", ".tsv"}:
        data, truncated = _bounded_bytes(path, maximum_preview_bytes)
        try:
            text = data.decode("utf-8")
            delimiter = "\t" if suffix == ".tsv" else ","
            rows = list(csv.reader(io.StringIO(text), delimiter=delimiter))
            return {
                **base,
                "kind": "table",
                "renderer": "table_viewer",
                "headers": rows[0] if rows else [],
                "preview_rows": rows[1:51],
                "preview_truncated": truncated or len(rows) > 51,
            }
        except (UnicodeDecodeError, csv.Error):
            return {**base, "kind": "unknown", "renderer": "file_metadata"}
    if suffix in _TEXT_SUFFIXES or (mime and mime.startswith("text/")):
        data, truncated = _bounded_bytes(path, maximum_preview_bytes)
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            return {**base, "kind": "binary", "renderer": "file_metadata"}
        classified = classify_text(text)
        return {**base, **classified, "preview_text": text, "preview_truncated": truncated}
    data, truncated = _bounded_bytes(path, min(maximum_preview_bytes, 8192))
    if b"\x00" not in data:
        try:
            text = data.decode("utf-8")
            return {**base, **classify_text(text), "preview_text": text, "preview_truncated": truncated}
        except UnicodeDecodeError:
            pass
    return {**base, "kind": "binary", "renderer": "file_metadata", "preview_truncated": truncated}


def interpret_execution(result: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    changes = result.get("workspace_changes", {}) if isinstance(result, dict) else {}
    paths = sorted(set(changes.get("created", [])) | set(changes.get("modified", [])))
    files: list[dict[str, Any]] = []
    for relative in paths:
        path = (workspace_root / relative).resolve()
        try:
            path.relative_to(workspace_root.resolve())
        except ValueError:
            continue
        if path.is_file():
            record = classify_file(path)
            record["relative_path"] = relative
            files.append(record)
    stdout = classify_text(str(result.get("stdout", "")))
    stderr = classify_text(str(result.get("stderr", "")))
    preferred = stdout if stdout["kind"] != "empty" else (stderr if stderr["kind"] != "empty" else {"kind": "files" if files else "empty", "renderer": "generated_files" if files else "empty_state"})
    return {
        "schema_version": 1,
        "status": "PASS",
        "stdout": stdout,
        "stderr": stderr,
        "files": files,
        "preferred_renderer": preferred.get("renderer", "text_viewer"),
        "unknown_output_fallback": "raw_text_and_file_metadata",
    }
