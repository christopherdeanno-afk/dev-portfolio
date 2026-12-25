#!/usr/bin/env python3
"""Verify the local generated dungeon demo art bundle."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "assets/processed/content_bundles/valdoth_generated_dungeon_demo_bundle.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bmp_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 54 or data[:2] != b"BM":
        raise ValueError(f"{path} is not a BMP")
    width, height = struct.unpack_from("<ii", data, 18)
    if width != 16 or abs(height) != 16:
        raise ValueError(f"{path} is not 16x16")
    bits = struct.unpack_from("<H", data, 28)[0]
    if bits != 32:
        raise ValueError(f"{path} is not an alpha-capable 32-bit BMP")
    return width, abs(height)


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source = ROOT / manifest["source_sheet"]["path"]
    if sha256(source) != manifest["source_sheet"]["sha256"]:
        raise ValueError("generated dungeon source sheet hash drifted")
    original = ROOT / manifest["derived_from"]["original_imagegen_output"]
    if sha256(original) != manifest["derived_from"]["sha256"]:
        raise ValueError("original generated dungeon image hash drifted")
    for frame in manifest["frames"]:
        path = ROOT / frame["path"]
        if sha256(path) != frame["sha256"]:
            raise ValueError(f"generated frame hash drifted: {path}")
        bmp_dimensions(path)
    print(f"verified {len(manifest['frames'])} generated dungeon demo BMP frames")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
