# Save Versioning

Each save records:
- save-format version;
- game/build compatibility metadata;
- stable hash/RNG/generator version set;
- content-library version/hash;
- schema versions;
- generated artifact manifests.

Loading dispatches to version-aware direct load or migration. Migrations operate on validated DTOs, preserve a source backup, and produce a new integrity-verified candidate before promotion.

Unsupported future versions fail safely and do not overwrite source data.
