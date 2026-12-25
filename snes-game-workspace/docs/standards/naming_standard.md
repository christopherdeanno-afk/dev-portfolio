---
russian_doll:
  document_id: DOC-BB5CD699FAF6
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/naming_standard.md
---
# Naming Standard

- Rust code follows conventional snake_case/PascalCase while preserving semantic owner vocabulary.
- Canonical content IDs are lowercase ASCII namespaced IDs using `[a-z0-9._-]`.
- Display/localized names are separate and mutable without identity change.
- Generated persistent IDs are opaque/deterministic, not display-name based.
- Filenames aid humans but are not persistent gameplay identity.
- Versioned algorithms carry explicit version labels in code/data/tests.
