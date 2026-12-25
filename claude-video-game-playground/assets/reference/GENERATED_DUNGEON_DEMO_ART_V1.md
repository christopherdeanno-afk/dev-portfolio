# Generated dungeon demo art

This is a presentation-only art pass for the local Valdoth dungeon demo. The
source image was generated with the built-in image generation workflow on
2026-12-18, then normalized into a 4×4 transparent 16px cell sheet and cropped
into SDL-native BMP frames. It does not replace the retained Kenney source
package and it has no gameplay, content, or save authority.

The source prompt asked for a cohesive 16-bit top-down dark-fantasy sheet with
floor and wall variants, player and skeleton silhouettes, a chest, descent rune,
torch, bones, pillar, cracked floor, and door. The normalized source is
`assets/source/sprites/generated/valdoth_dungeon_demo_sheet_v1.png`; the
runtime crops are under `assets/processed/sprite_atlases/` with the
`valdoth_generated_*_v1.bmp` prefix.

This bundle is intentionally a demo-quality visual layer. It should be
replaced or expanded through the asset pipeline before release packaging.
