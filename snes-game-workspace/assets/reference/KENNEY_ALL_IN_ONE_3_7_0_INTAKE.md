# Kenney Game Assets All-in-1 3.7.0 — Provenance Intake

## Source preserved outside the repository

- Owner-supplied local archive, moved into the nonshipping source vault:
  `assets/source/_vendor_source_archives/kenney/Kenney Game Assets All-in-1 3.7.0.zip`
- Archive size at intake: 517 MB
- Archive entries: 93,371
- SHA-256:
  `eca2c5a14f6a27c9cfacab06be00a5c0694d9423a5ed051942656a4e0871af36`
- Recorded intake date: 2026-08-25

The full vendor archive remains the owner-preserved source package and is not
tracked in this Git repository or included in a player build. The local download
folder also contains older 3.4.0 platform archives; 3.7.0 is the selected
intake source because it is the newest supplied all-in-one archive.

## License evidence

The owner supplied Kenney's purchase notice stating that the pack is licensed
under Creative Commons Zero 1.0. The embedded
`2D assets/Roguelike Dungeon Pack/License.txt` independently identifies the
pack as CC0 and explicitly permits personal, educational, and commercial use;
credit is encouraged but not mandatory. Retain this provenance record even
though attribution is not required.

## Valdoth-relevant candidate sources

These are candidates for future deliberate extraction and processing, not
approved runtime assets:

- `2D assets/Roguelike Base Pack` — base world/map spritesheet and sample maps.
- `2D assets/Roguelike Characters Pack` — character sheet candidates.
- `2D assets/Roguelike Dungeon Pack` — dungeon props, environment, and effects
  candidates.
- `2D assets/Roguelike Interior Pack` — town/interior prop candidates.
- `2D assets/Tiny Dungeon` and `2D assets/Micro Roguelike` — compact tile and
  procedural-generation study candidates; their visual scale/style requires
  review before use.
- `Audio/RPG Audio` — future SFX candidates.
- `UI assets/Fantasy UI Borders` — future UI framing candidates.

## Intake boundary

No Kenney pixels, audio, source maps, previews, or metadata are runtime-bound
yet. Do not bulk-copy the archive into `assets/source`, `assets/processed`, or
a release package. Each promoted source must have a stable asset ID, category,
dimensions/frame/pivot metadata, provenance link to this intake, and a
reproducible processing record before a content record or runtime system refers
to it.
