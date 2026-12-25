# Rendering Architecture

Purpose-built late-16-bit/SNES-plus 2D renderer: tilemaps, sprite batches, ordered layers, animation, camera, palette-aware effects, particles, text/UI, limited lighting/shadows/transparency, crisp scaling.

## Simulation/presentation boundary
Gameplay produces immutable/read-only render snapshots or commands. Rendering may interpolate presentation but never mutates gameplay truth.

## Coordinate contract
- 16x16 logical-pixel tile grid;
- simulation positions are fixed-point subpixels;
- rendering converts simulation -> logical pixels -> camera/view -> output pixels;
- world math is independent of monitor resolution;
- actor default visual pivot is bottom-center/feet unless metadata overrides;
- tile default anchor is top-left;
- collision is authored metadata, never sprite alpha.

## Pixel-art policy
Lossless source, nearest-neighbor default, no automatic blur, integer scaling preferred. Pixel-perfect mode may letterbox/pillarbox. Final internal viewport/aspect remains deferred until real art tests.

## Atlases
Planning target 2048x2048 pages, 4096x4096 upper candidate subject to evidence. Atlas placement is build metadata, never persistent identity.

## Diagnostics
Support debug draw, tile/chunk bounds, collision, entity/generation IDs, camera bounds, batch/overdraw metrics, screenshots and golden capture.
