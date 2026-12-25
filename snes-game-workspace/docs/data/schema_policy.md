# Schema Policy

Every persisted/shipped structured data family has an explicit schema version and bounded validation rules.

Requirements:
- numeric ranges and string/list/map size limits;
- required/optional fields;
- stable ID/reference types;
- unknown-field compatibility policy;
- semantic cross-reference validation beyond syntax;
- no executable code payloads;
- canonical ordering where determinism/hash/selection depends on collections.

Schema evolution is classified as additive-compatible, migration-required, or unsupported/breaking. Parsing successfully is not sufficient for semantic validity.
