---
russian_doll:
  document_id: DOC-DA7D3E028276
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/sprite_standard.md
---
# Sprite Standard

## Source
- lossless PNG baseline for pixel art;
- preserve original provenance/license;
- true-color or indexed source allowed; runtime conversion is pipeline-owned;
- no lossy resampling.

## Logical grid
- base tile: 16x16 logical pixels;
- sprite dimensions may vary but align to the grid where appropriate;
- actor default pivot: bottom-center at feet/contact;
- props/tiles declare explicit anchors;
- collision/hurt/hit boxes are metadata/domain definitions, never alpha-derived.

## Sampling/scaling
Nearest-neighbor default for pixel-art layers. Integer scaling preferred; pixel-perfect mode supported. Palette swaps/overlays allowed when validated.

## Atlas metadata
Processed frames have stable asset ID, page/rect, dimensions, pivot, animation membership, optional attachment points and provenance. Atlas placement is not persistent identity.

## Modular sprites
NPC/enemy/item composition may combine base/body, clothing/armor/weapon/accessory/effect layers and palettes. Layer dimensions/pivots/frame sets must validate before promotion.
