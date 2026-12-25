#!/usr/bin/env python3
"""Verify the reference-backed Valdoth dungeon art bundle."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "assets/processed/content_bundles/valdoth_reference_dungeon_art_bundle.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bmp_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 54 or data[:2] != b"BM":
        raise ValueError(f"{path} is not a BMP")
    width, height = struct.unpack_from("<ii", data, 18)
    bits = struct.unpack_from("<H", data, 28)[0]
    if bits != 32:
        raise ValueError(f"{path} is not an alpha-capable 32-bit BMP")
    return width, abs(height)


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source_sheet = ROOT / manifest["source_sheet"]["path"]
    if sha256(source_sheet) != manifest["source_sheet"]["sha256"]:
        raise ValueError("reference dungeon source sheet hash drifted")
    for source in manifest["source_images"]:
        path = ROOT / source["path"]
        if sha256(path) != source["sha256"]:
            raise ValueError(f"reference source image hash drifted: {path}")
    for frame in manifest["frames"]:
        path = ROOT / frame["path"]
        if sha256(path) != frame["sha256"]:
            raise ValueError(f"reference dungeon frame hash drifted: {path}")
        width, height = bmp_dimensions(path)
        if (width, height) != (frame["width"], frame["height"]):
            raise ValueError(f"reference dungeon frame dimensions drifted: {path}")
    print(f"verified {len(manifest['frames'])} reference-backed dungeon art frames")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
