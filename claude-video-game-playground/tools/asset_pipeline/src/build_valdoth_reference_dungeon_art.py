#!/usr/bin/env python3
"""Build the reference-backed Valdoth dungeon runtime art bundle.

The intake sheets are intentionally retained as the visual source of truth.
This script crops their authored pixel-art-like elements, removes the neutral
presentation background, and writes SDL-native 32-bit BMP frames.  It does not
change gameplay or content IDs.
"""

from __future__ import annotations

import hashlib
import json
import statistics
import subprocess
from collections import deque
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "assets/processed/sprite_atlases"
SOURCE_OUT = ROOT / "assets/source/sprites/generated/valdoth_reference_dungeon_art_sheet_v1.png"
MANIFEST_OUT = ROOT / "assets/processed/content_bundles/valdoth_reference_dungeon_art_bundle.json"

TILES = "assets/reference/valdoth_intake_20260825_dungeon_tiles_kit.png"
PROPS = "assets/reference/valdoth_intake_20260825_dungeon_props_kit.png"
PORTALS = "assets/reference/valdoth_intake_20260825_dungeon_portals_kit.png"
PLAYER = "assets/reference/valdoth_intake_20260825_hooded_delver_sheet.png"
ENEMY = "assets/reference/valdoth_intake_20260825_skeletal_guard_sheet.png"

# (bundle name, source path, crop box, output size, padding around detected art)
SPECS: list[tuple[str, str, tuple[int, int, int, int], tuple[int, int], int]] = []

# The five modular floor swatches in the intake tile kit.
for index, box in enumerate(
    [(35, 45, 168, 181), (187, 45, 319, 181), (340, 45, 474, 181), (500, 45, 635, 181), (654, 45, 790, 181)],
    start=1,
):
    SPECS.append((f"floor_{index}", TILES, box, (16, 16), 0))

# Three wall materials with different brick rhythms.
for index, box in enumerate(
    [(35, 205, 270, 352), (296, 205, 486, 352), (505, 205, 635, 352)],
    start=1,
):
    SPECS.append((f"wall_{index}", TILES, box, (16, 16), 0))

# Player rows: front, rear, profile, profile attack.  The runtime chooses the
# appropriate frame from facing so the character is not a single static icon.
for name, box in zip(
    ("player_front", "player_back", "player_side", "player_attack"),
    [(0, 0, 313, 313), (313, 313, 626, 626), (0, 626, 313, 939), (939, 939, 1254, 1254)],
):
    SPECS.append((name, PLAYER, box, (32, 32), 8))

# Skeleton poses from the first column of each pose row.
for name, box in zip(
    ("enemy_front", "enemy_back", "enemy_side", "enemy_attack"),
    [(0, 0, 280, 280), (280, 280, 560, 560), (560, 560, 840, 840), (0, 560, 280, 840)],
):
    SPECS.append((name, ENEMY, box, (32, 32), 8))

# Props and objective visuals.
SPECS.extend(
    [
        ("torch", PROPS, (70, 55, 310, 370), (24, 24), 8),
        ("wall_torch", PROPS, (70, 55, 310, 370), (24, 24), 8),
        ("bones", PROPS, (65, 470, 370, 760), (24, 24), 8),
        ("pillar", PROPS, (640, 700, 930, 1086), (24, 24), 8),
        ("chest", PROPS, (350, 700, 650, 1086), (24, 24), 8),
        # The blue rune platform occupies the upper-right portal slot.
        ("descent", PORTALS, (700, 20, 1448, 620), (32, 32), 10),
        # The sealed skull door occupies the lower portal slot.
        ("door", PORTALS, (360, 600, 1090, 1070), (32, 32), 12),
    ]
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def remove_neutral_background(image: Image.Image, tolerance: int = 24) -> Image.Image:
    """Flood-fill the neutral gray presentation backdrop, preserving art."""

    image = image.convert("RGBA")
    pixels = image.load()
    width, height = image.size
    border = []
    for x in range(width):
        border.extend((pixels[x, 0], pixels[x, height - 1]))
    for y in range(height):
        border.extend((pixels[0, y], pixels[width - 1, y]))
    background = tuple(int(statistics.median([pixel[channel] for pixel in border])) for channel in range(3))

    def is_background(pixel: tuple[int, int, int, int]) -> bool:
        distance = sum((int(pixel[channel]) - background[channel]) ** 2 for channel in range(3)) ** 0.5
        # The backdrop is neutral; this keeps steel highlights and warm sprite
        # pixels even when their luminance is similar to the backdrop.
        return distance <= tolerance and max(pixel[:3]) - min(pixel[:3]) <= 20

    queue: deque[tuple[int, int]] = deque()
    seen: set[tuple[int, int]] = set()
    for x in range(width):
        for y in (0, height - 1):
            if is_background(pixels[x, y]):
                queue.append((x, y))
                seen.add((x, y))
    for y in range(height):
        for x in (0, width - 1):
            if is_background(pixels[x, y]) and (x, y) not in seen:
                queue.append((x, y))
                seen.add((x, y))

    while queue:
        x, y = queue.popleft()
        pixels[x, y] = (0, 0, 0, 0)
        for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            nx, ny = neighbor
            if 0 <= nx < width and 0 <= ny < height and neighbor not in seen and is_background(pixels[nx, ny]):
                seen.add(neighbor)
                queue.append(neighbor)
    return image


def crop_frame(source: Path, box: tuple[int, int, int, int], size: tuple[int, int], padding: int) -> Image.Image:
    cropped = Image.open(source).crop(box)
    # The intake floor swatches contain hard source-sheet seams. A one-pixel
    # soften before the 16px reduction keeps their stone variation while
    # preventing a repeated black line from reading as a UI grid in play.
    if source.as_posix().endswith("dungeon_tiles_kit.png") and box[1] == 45:
        cropped = cropped.filter(ImageFilter.GaussianBlur(1))
    image = remove_neutral_background(cropped)
    image = remove_small_components(image)
    bounds = image.getchannel("A").getbbox()
    if bounds:
        image = image.crop(
            (
                max(0, bounds[0] - padding),
                max(0, bounds[1] - padding),
                min(image.width, bounds[2] + padding),
                min(image.height, bounds[3] + padding),
            )
        )
    image.thumbnail(size, Image.Resampling.LANCZOS)
    output = Image.new("RGBA", size, (0, 0, 0, 0))
    output.alpha_composite(image, ((size[0] - image.width) // 2, (size[1] - image.height) // 2))
    # LANCZOS can leave one-pixel color ghosts around transparent silhouettes.
    # They become bright specks when SDL composites the BMP over the dungeon.
    for y in range(size[1]):
        for x in range(size[0]):
            red, green, blue, alpha = output.getpixel((x, y))
            if alpha < 32:
                output.putpixel((x, y), (0, 0, 0, 0))
    # The loose-bone reference crop includes a detached ground shadow. It
    # becomes a distracting black scanline at 16px, so retain the bones and
    # discard the final shadow rows.
    if box[1] == 470 and size == (24, 24):
        for y in range(21, 24):
            for x in range(24):
                output.putpixel((x, y), (0, 0, 0, 0))
    return output


def remove_small_components(image: Image.Image, minimum_pixels: int = 10) -> Image.Image:
    """Drop isolated generator specks without erasing real prop fragments."""

    pixels = image.getchannel("A")
    width, height = image.size
    alpha = pixels.load()
    seen: set[tuple[int, int]] = set()
    components: list[list[tuple[int, int]]] = []
    for y in range(height):
        for x in range(width):
            if not alpha[x, y] or (x, y) in seen:
                continue
            queue: deque[tuple[int, int]] = deque([(x, y)])
            seen.add((x, y))
            component: list[tuple[int, int]] = []
            while queue:
                px, py = queue.popleft()
                component.append((px, py))
                for neighbor in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                    nx, ny = neighbor
                    if (
                        0 <= nx < width
                        and 0 <= ny < height
                        and alpha[nx, ny]
                        and neighbor not in seen
                    ):
                        seen.add(neighbor)
                        queue.append(neighbor)
            components.append(component)
    for component in components:
        if len(component) < minimum_pixels:
            for x, y in component:
                image.putpixel((x, y), (0, 0, 0, 0))
    return image


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    SOURCE_OUT.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_OUT.parent.mkdir(parents=True, exist_ok=True)

    frames: list[dict[str, object]] = []
    rendered: list[tuple[str, Image.Image]] = []
    for name, source_path, box, size, padding in SPECS:
        source = ROOT / source_path
        frame = crop_frame(source, box, size, padding)
        output = OUT / f"valdoth_reference_{name}_v1.bmp"
        png_staging = output.with_suffix(".png")
        frame.save(png_staging, format="PNG")
        subprocess.run(
            ["convert", str(png_staging), "-alpha", "on", str(output)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        png_staging.unlink()
        frames.append(
            {
                "name": name,
                "path": output.relative_to(ROOT).as_posix(),
                "sha256": sha256(output),
                "width": size[0],
                "height": size[1],
                "source_path": source_path,
                "source_crop": list(box),
            }
        )
        rendered.append((name, frame))

    # Keep a compact transparent source sheet for human review and provenance.
    cell = 40
    columns = 8
    rows = (len(rendered) + columns - 1) // columns
    sheet = Image.new("RGBA", (columns * cell, rows * cell), (34, 34, 39, 255))
    for index, (_, frame) in enumerate(rendered):
        scaled = frame.copy()
        scaled.thumbnail((cell - 4, cell - 4), Image.Resampling.NEAREST)
        x = (index % columns) * cell + (cell - scaled.width) // 2
        y = (index // columns) * cell + (cell - scaled.height) // 2
        sheet.alpha_composite(scaled, (x, y))
    sheet.save(SOURCE_OUT, format="PNG")

    source_paths = sorted({entry["source_path"] for entry in frames})
    manifest = {
        "schema_version": 1,
        "bundle_id": "bundle.valdoth.reference_dungeon_art.v1",
        "status": "verified_local_reference_backed_bundle",
        "source_images": [{"path": path, "sha256": sha256(ROOT / path)} for path in source_paths],
        "source_sheet": {"path": SOURCE_OUT.relative_to(ROOT).as_posix(), "sha256": sha256(SOURCE_OUT)},
        "format": "bmp_sdl_native",
        "frames": frames,
    }
    MANIFEST_OUT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"built {len(frames)} reference-backed dungeon frames")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
