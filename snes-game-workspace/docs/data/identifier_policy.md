# Identifier Policy

Identifiers are separated by purpose.

## Canonical content IDs
Human-authored/shipped definitions use stable namespaced IDs such as `enemy.cave_slime.base`.

Rules:
- lowercase ASCII canonical form;
- restricted `[a-z0-9._-]` grammar;
- immutable once released except explicit alias/migration;
- registry collision check;
- canonical byte-order sorting for deterministic pools.

Display names and filenames are not identity. Runtime bundles may compile canonical IDs to compact keys after collision checking; persistent state retains stable identity sufficient to survive bundle reorder.

## Generated local instance IDs
Persistent generated instances use 128-bit deterministic IDs derived from stable artifact path/seed/version/ordinal inputs or an artifact-local deterministic allocator. Ephemeral runtime handles are separate and may recycle with generation counters.

## Remote IDs
Economically valuable item/transaction/ownership IDs are opaque server/platform-authoritative identifiers and cannot be minted from local save state.
