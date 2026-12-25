# Stable Hashing

## v1 algorithm
Persistent seed derivation and content-integrity hashing use a project-defined **BLAKE3-based** canonical byte contract.

Never use Rust `DefaultHasher`, randomized hash-map state, filesystem ordering, pointer addresses, locale-dependent transforms, or platform-native layout for persistent identity.

## Canonical encoding
- fixed ASCII domain/version prefix;
- explicit type tag;
- length-prefixed UTF-8 strings after canonical validation;
- little-endian fixed-width integers;
- exact raw seed/hash bytes;
- repeated fields in schema-defined order.

Ambiguous concatenation is forbidden.

Golden vectors cover boundary values, representative nested paths and cross-platform encoding. Output change requires a new derivation version.
