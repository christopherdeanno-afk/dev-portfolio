#!/usr/bin/env python3
"""Build or verify Valdoth's first processed Kenney art bundle.

The player build consumes the committed 16×16 BMP derivatives, not source PNG
sheets and not the local 517 MB vendor archive.  BMP is intentionally used for
this narrow SDL3 renderer proof because SDL3 loads it natively; the shipped
game therefore has no SDL_image or system PNG-decoder requirement.

`--write` is a development-only, explicit regeneration action and needs the
ImageMagick `convert` executable.  Plain verification needs Python's standard
library only, so Cargo's regular contract test does not acquire an image-tool
dependency.  `--with-pixel-check` additionally uses `convert` to prove each
committed BMP is pixel-identical to its declared source-sheet crop.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANIFEST_PATH = ROOT / "assets" / "asset_manifest.json"
CELL_SIZE_PX = 16
CELL_STRIDE_PX = 17

FRAME_SPECS = (
    {
        "asset_id": "asset.valdoth.frame.overworld.grass.kenney_base.v1",
        "source_asset_id": "asset.valdoth.tileset.overworld.kenney_roguelike_base.v1",
        "source_path": "assets/source/sprites/tilesets/overworld/kenney_roguelike_base_v1.png",
        "source_cell": {"column": 5, "row": 25},
        "runtime_path": "assets/processed/tilesets/valdoth_kenney_overworld_grass_v1.bmp",
    },
    {
        "asset_id": "asset.valdoth.frame.dungeon.floor.kenney_dungeon.v1",
        "source_asset_id": "asset.valdoth.tileset.dungeon.kenney_roguelike_dungeon.v1",
        "source_path": "assets/source/sprites/tilesets/dungeons/kenney_roguelike_dungeon_v1.png",
        "source_cell": {"column": 9, "row": 9},
        "runtime_path": "assets/processed/tilesets/valdoth_kenney_dungeon_floor_v1.bmp",
    },
    {
        "asset_id": "asset.valdoth.frame.dungeon.wall.kenney_dungeon.v1",
        "source_asset_id": "asset.valdoth.tileset.dungeon.kenney_roguelike_dungeon.v1",
        "source_path": "assets/source/sprites/tilesets/dungeons/kenney_roguelike_dungeon_v1.png",
        "source_cell": {"column": 9, "row": 5},
        "runtime_path": "assets/processed/tilesets/valdoth_kenney_dungeon_wall_v1.bmp",
    },
    {
        "asset_id": "asset.valdoth.frame.player.adventurer.kenney_characters.v1",
        "source_asset_id": "asset.valdoth.sprite.characters.kenney_roguelike_characters.v1",
        "source_path": "assets/source/sprites/enemies/kenney_roguelike_characters_v1.png",
        "source_cell": {"column": 0, "row": 6},
        "runtime_path": "assets/processed/sprite_atlases/valdoth_kenney_player_adventurer_v1.bmp",
    },
    {
        "asset_id": "asset.valdoth.frame.encounter.marker.kenney_characters.v1",
        "source_asset_id": "asset.valdoth.sprite.characters.kenney_roguelike_characters.v1",
        "source_path": "assets/source/sprites/enemies/kenney_roguelike_characters_v1.png",
        "source_cell": {"column": 0, "row": 3},
        "runtime_path": "assets/processed/sprite_atlases/valdoth_kenney_encounter_marker_v1.bmp",
    },
)


def fail(message: str) -> None:
    raise ValueError(message)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_rect(spec: dict[str, object]) -> dict[str, int]:
    cell = spec["source_cell"]
    if not isinstance(cell, dict):
        fail(f"{spec['asset_id']} has an invalid source_cell")
    column = cell.get("column")
    row = cell.get("row")
    if not isinstance(column, int) or not isinstance(row, int) or column < 0 or row < 0:
        fail(f"{spec['asset_id']} source_cell must have non-negative integer coordinates")
    return {
        "x": column * CELL_STRIDE_PX,
        "y": row * CELL_STRIDE_PX,
        "width": CELL_SIZE_PX,
        "height": CELL_SIZE_PX,
    }


def bmp_metadata(path: Path) -> dict[str, int]:
    data = path.read_bytes()
    if len(data) < 54 or data[:2] != b"BM":
        fail(f"{path} is not a readable BMP")
    declared_size = struct.unpack_from("<I", data, 2)[0]
    pixel_offset = struct.unpack_from("<I", data, 10)[0]
    dib_size = struct.unpack_from("<I", data, 14)[0]
    if declared_size != len(data) or dib_size < 40 or pixel_offset >= len(data):
        fail(f"{path} has an invalid BMP header")
    width, height = struct.unpack_from("<ii", data, 18)
    planes, bits_per_pixel = struct.unpack_from("<HH", data, 26)
    if width <= 0 or height == 0 or planes != 1 or bits_per_pixel not in {8, 24, 32}:
        fail(f"{path} has unsupported BMP dimensions or pixel format")
    return {
        "width": width,
        "height": abs(height),
        "bits_per_pixel": bits_per_pixel,
    }


def run_convert(arguments: list[str]) -> subprocess.CompletedProcess[bytes]:
    convert = shutil.which("convert")
    if convert is None:
        fail("ImageMagick `convert` is required for --write or --with-pixel-check")
    return subprocess.run(
        [convert, *arguments],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def write_frames() -> None:
    for spec in FRAME_SPECS:
        source = ROOT / str(spec["source_path"])
        destination = ROOT / str(spec["runtime_path"])
        if not source.is_file():
            fail(f"missing selected source image: {source}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        rect = source_rect(spec)
        geometry = f"{rect['width']}x{rect['height']}+{rect['x']}+{rect['y']}"
        run_convert([str(source), "-crop", geometry, "+repage", "-alpha", "on", str(destination)])
        print(f"wrote {destination.relative_to(ROOT)}")


def pixels_for_source_crop(spec: dict[str, object]) -> bytes:
    rect = source_rect(spec)
    geometry = f"{rect['width']}x{rect['height']}+{rect['x']}+{rect['y']}"
    return run_convert([str(ROOT / str(spec["source_path"])), "-crop", geometry, "+repage", "RGBA:-"]).stdout


def pixels_for_bmp(spec: dict[str, object]) -> bytes:
    return run_convert([str(ROOT / str(spec["runtime_path"])), "RGBA:-"]).stdout


def verify_manifest(with_pixel_check: bool) -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 2:
        fail("asset manifest must use schema version 2 after runtime-art promotion")
    if manifest.get("status") != "source_and_runtime_bundle_verified":
        fail("asset manifest must declare the verified source-plus-runtime-bundle state")

    source_assets = manifest.get("assets")
    bundles = manifest.get("runtime_bundles")
    if not isinstance(source_assets, list) or not isinstance(bundles, list) or len(bundles) != 1:
        fail("asset manifest must declare source assets and exactly one runtime bundle")
    source_by_id = {asset.get("asset_id"): asset for asset in source_assets if isinstance(asset, dict)}
    bundle = bundles[0]
    if not isinstance(bundle, dict):
        fail("runtime bundle must be an object")
    if bundle.get("bundle_id") != "bundle.valdoth.kenney_starter_art.v1":
        fail("runtime bundle ID drifted")
    if bundle.get("format") != "bmp_sdl_native":
        fail("runtime bundle must remain SDL-native BMP")
    bundle_manifest_path = bundle.get("runtime_bundle_manifest_path")
    if not isinstance(bundle_manifest_path, str) or not (ROOT / bundle_manifest_path).is_file():
        fail("runtime bundle must point to a committed player-package bundle manifest")
    frames = bundle.get("frames")
    if not isinstance(frames, list) or len(frames) != len(FRAME_SPECS):
        fail("runtime bundle must contain exactly the declared starter frames")
    frames_by_id = {frame.get("asset_id"): frame for frame in frames if isinstance(frame, dict)}
    if len(frames_by_id) != len(FRAME_SPECS):
        fail("runtime bundle frame IDs must be unique")

    for spec in FRAME_SPECS:
        asset_id = str(spec["asset_id"])
        source_id = str(spec["source_asset_id"])
        source_asset = source_by_id.get(source_id)
        frame = frames_by_id.get(asset_id)
        if not isinstance(source_asset, dict) or not isinstance(frame, dict):
            fail(f"{asset_id} does not link to a declared source asset and runtime frame")
        if source_asset.get("source_path") != spec["source_path"]:
            fail(f"{asset_id} source path does not match its declared source asset")
        if frame.get("source_asset_id") != source_id:
            fail(f"{asset_id} source asset binding drifted")
        if frame.get("source_cell") != spec["source_cell"]:
            fail(f"{asset_id} source cell binding drifted")
        if frame.get("source_rect_px") != source_rect(spec):
            fail(f"{asset_id} source rectangle drifted")
        if frame.get("runtime_path") != spec["runtime_path"]:
            fail(f"{asset_id} runtime path drifted")
        if frame.get("runtime_format") != "bmp_sdl_native":
            fail(f"{asset_id} runtime format must remain SDL-native BMP")

        runtime_path = ROOT / str(spec["runtime_path"])
        if not runtime_path.is_file():
            fail(f"{asset_id} runtime BMP is missing")
        actual_hash = sha256(runtime_path)
        if frame.get("runtime_sha256") != actual_hash:
            fail(f"{asset_id} runtime BMP hash drifted")
        if bmp_metadata(runtime_path) != frame.get("bmp"):
            fail(f"{asset_id} runtime BMP metadata drifted")
        if bmp_metadata(runtime_path)["width"] != CELL_SIZE_PX or bmp_metadata(runtime_path)["height"] != CELL_SIZE_PX:
            fail(f"{asset_id} runtime BMP must be a 16 by 16 frame")
        if with_pixel_check and pixels_for_source_crop(spec) != pixels_for_bmp(spec):
            fail(f"{asset_id} BMP pixels do not match the declared source-sheet crop")

    player_bundle = json.loads((ROOT / bundle_manifest_path).read_text(encoding="utf-8"))
    if player_bundle.get("schema_version") != 1:
        fail("player-package bundle manifest must use schema version 1")
    if player_bundle.get("bundle_id") != bundle.get("bundle_id"):
        fail("player-package bundle manifest does not match the root bundle ID")
    package_policy = player_bundle.get("player_package_policy")
    if not isinstance(package_policy, dict) or package_policy.get("native_decoder_requirement") != (
        "SDL3 core BMP loader only; SDL_image is not required by this art bundle."
    ):
        fail("player-package bundle must retain its SDL-native decoder boundary")
    package_files = player_bundle.get("files")
    if not isinstance(package_files, list) or len(package_files) != len(FRAME_SPECS):
        fail("player-package bundle must list exactly the declared starter frames")
    expected_package_files = [
        {
            "asset_id": frame["asset_id"],
            "path": frame["runtime_path"],
            "sha256": frame["runtime_sha256"],
        }
        for frame in frames
        if isinstance(frame, dict)
    ]
    if sorted(package_files, key=lambda item: item.get("asset_id", "")) != sorted(
        expected_package_files, key=lambda item: item["asset_id"]
    ):
        fail("player-package file list does not match the root runtime bundle")

    print(f"verified {len(source_assets)} Kenney starter source assets and {len(FRAME_SPECS)} runtime frames")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate only the five declared BMP frames")
    parser.add_argument(
        "--with-pixel-check",
        action="store_true",
        help="also prove source-crop/BMP RGBA equality through ImageMagick",
    )
    arguments = parser.parse_args()
    if arguments.write:
        write_frames()
    verify_manifest(arguments.with_pixel_check)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError, subprocess.CalledProcessError) as error:
        print(f"Valdoth Kenney runtime-art pipeline failed: {error}", file=sys.stderr)
        raise SystemExit(1)
