#!/usr/bin/env python3
"""Verify the committed Valdoth Kenney starter-source manifest.

This development-only tool validates stable IDs, provenance linkage, exact
source hashes, PNG headers, and explicit 16px/1px source layouts. The separate
runtime-art verifier validates the promoted BMP derivatives; this checker keeps
the source contract independently honest.
"""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
ROOT = Path(__file__).resolve().parents[3]
MANIFEST_PATH = ROOT / "assets" / "asset_manifest.json"


def fail(message: str) -> None:
    raise ValueError(message)


def png_header(source_path: Path) -> dict[str, int]:
    data = source_path.read_bytes()
    if len(data) < 33 or data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR":
        fail(f"{source_path} is not a readable PNG with an IHDR header")
    width, height, bit_depth, color_type, compression, filter_method, interlace = (
        struct.unpack(">IIBBBBB", data[16:29]
        )
    )
    if compression != 0 or filter_method != 0 or interlace != 0:
        fail(f"{source_path} uses an unsupported source PNG header")
    return {
        "width": width,
        "height": height,
        "bit_depth": bit_depth,
        "color_type": color_type,
    }


def main() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 2:
        fail("asset manifest must use schema version 2")
    if manifest.get("status") != "source_and_runtime_bundle_verified":
        fail("asset manifest must declare the verified source-plus-runtime-bundle state")
    packages = manifest.get("source_packages")
    assets = manifest.get("assets")
    if not isinstance(packages, list) or not isinstance(assets, list) or len(assets) != 5:
        fail("manifest must declare one or more packages and exactly five starter sources")
    package_ids = {package.get("source_package_id") for package in packages}
    if package_ids != {"source.kenney.all_in_one.3_7_0"}:
        fail("manifest must declare the selected Kenney 3.7.0 source package")
    if not (ROOT / packages[0].get("provenance_record", "")).is_file():
        fail("source package provenance record is missing")

    seen_ids: set[str] = set()
    for asset in assets:
        asset_id = asset.get("asset_id")
        if not isinstance(asset_id, str) or not asset_id.startswith("asset.valdoth."):
            fail("every source asset needs an asset.valdoth stable ID")
        if asset_id in seen_ids:
            fail(f"duplicate stable asset ID: {asset_id}")
        seen_ids.add(asset_id)
        if asset.get("source_package_id") not in package_ids:
            fail(f"{asset_id} references an undeclared source package")
        if asset.get("runtime_status") != "unprocessed_source":
            fail(f"{asset_id} must not be claimed as a runtime asset")

        source_path = ROOT / asset.get("source_path", "")
        if not source_path.is_file() or not source_path.is_relative_to(ROOT / "assets" / "source"):
            fail(f"{asset_id} source path must be a committed asset source file")
        actual_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
        if actual_hash != asset.get("source_sha256"):
            fail(f"{asset_id} source hash does not match the manifest")
        if png_header(source_path) != asset.get("png"):
            fail(f"{asset_id} PNG header does not match the manifest")

        layout = asset.get("tile_layout")
        if layout != {"cell_width_px": 16, "cell_height_px": 16, "margin_px": 1}:
            fail(f"{asset_id} requires the verified 16px tile / 1px margin source layout")

    print(f"verified {len(assets)} Kenney starter source assets from {MANIFEST_PATH}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"asset manifest verification failed: {error}", file=sys.stderr)
        raise SystemExit(1)
