---
russian_doll:
  document_id: DOC-730E8626E2B0
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/error_handling_standard.md
---
# Error Handling Standard

Error classes:
- user/config/content;
- recoverable I/O/platform/device;
- save compatibility/corruption;
- optional network/service;
- security/integrity;
- internal invariant/fatal bug.

Rules:
- expected failures do not panic;
- errors include stable category/code plus context;
- save failures preserve prior good data;
- optional network failure degrades only optional features;
- required content/reference failure stops safely rather than random-substituting;
- fatal invariant errors capture diagnostics and stop further persistence mutation;
- release `panic=abort` is compatible because normal control flow never depends on unwinding.
