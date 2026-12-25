# Serialization Policy

Serialization is explicit, versioned, bounded and independent of in-memory Rust representation.

Rules:
- no raw memory dumps/transmute persistence;
- fixed integer widths and canonical byte order where binary format defines values;
- explicit/stable enum/variant tags;
- canonical ordering for maps/sets when determinism matters;
- lengths validated before allocation;
- corrupt/truncated input returns typed errors;
- network/economy input treated as hostile;
- save writes integrity-checked and atomically promoted.

The exact Rust codec crate/physical save container is implementation-selected under this contract.
