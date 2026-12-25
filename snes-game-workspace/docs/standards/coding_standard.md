---
russian_doll:
  document_id: DOC-AD7847C7C934
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/coding_standard.md
---
# Coding Standard

## Rust
- stable pinned toolchain;
- `rustfmt` and `clippy` in CI when code begins;
- explicit domain newtypes over ambiguous primitive parameters;
- no global mutable gameplay state;
- expected failures use typed `Result`;
- unsafe code requires narrow scope, owner documentation and dedicated tests;
- no hidden wall-clock/randomness in deterministic code;
- no filesystem/hash-map iteration order as game logic order;
- cross-owner APIs document invariants.

## Python tools
Development-only, deterministic/reproducible when generating shipping content, machine-readable output where applicable, and never required to launch the player build.
