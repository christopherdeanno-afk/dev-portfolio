---
russian_doll:
  document_id: DOC-457AF2854F47
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/testing_standard.md
---
# Testing Standard

A capability is not verified because code exists or compiles.

For each implemented owner:
1. unit tests for pure/local rules;
2. boundary/integration tests;
3. failure-path tests;
4. deterministic/golden tests if persistent/replay-relevant;
5. scale/performance tests if growth is material;
6. retained evidence/report;
7. documentation/current-truth reconciliation.

Deterministic fixtures declare seed/IDs and relevant version set. Historical expected hashes remain evidence unless a new version intentionally changes output.

Every reproducible production bug should gain a regression fixture/test/replay when practical.
