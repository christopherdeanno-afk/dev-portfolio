# Reference-backed dungeon art

This bundle promotes the retained intake sheets into the runtime art path. The
source images remain under `assets/reference/`; the build script
`tools/asset_pipeline/src/build_valdoth_reference_dungeon_art.py` removes their
neutral presentation background, crops the modular elements, and writes
SDL-native 32-bit BMP frames under `assets/processed/sprite_atlases/`.

The bundle is presentation-only. It supplies five floor variants, three wall
variants, player and enemy poses, props, torches, a chest, a rune descent, and
the sealed door. It does not define gameplay IDs, actor behavior, collision, or
save data. The manifest and verifier are:

- `assets/processed/content_bundles/valdoth_reference_dungeon_art_bundle.json`
- `tools/asset_pipeline/src/verify_valdoth_reference_dungeon_art.py`

The runtime enum retains the earlier generated demo frames for rollback and
provenance, while the generated expedition presentation now selects these
reference-backed frames.
