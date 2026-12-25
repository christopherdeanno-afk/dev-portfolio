# Master Seed Contract

Every new save receives a stable **256-bit master world seed**.

## Creation
- normal new game: bytes come from the OS cryptographic random source through the platform abstraction;
- deterministic tests/challenges: caller may supply explicit seed/share code;
- wall-clock time is never the only entropy source.

The exact master seed is stored in the save manifest and never changes.

Domain seeds are derived from versioned canonical inputs: derivation version/domain tag, master seed, stable owner/content/dungeon/floor/entity identifiers as applicable, and explicit generation context/version data.

The master seed is not the complete compatibility contract; generator/content/schema versions and committed selected identities also matter.
