# Immutable Source Exports

Status: **PASS 01 BOUNDED SOURCE-CUSTODY PATH IMPLEMENTED**

The current code creates a separate preserved copy, verifies SHA-256 and byte
size against the source, checks that the source did not change during copying,
rejects symlink inputs, and makes the preserved payload read-only when the host
permits it.

This is not a claim of filesystem-level immutability against a hostile owner or
administrator. The verified property is bounded preservation/integrity behavior
under the pass-01 tests.
