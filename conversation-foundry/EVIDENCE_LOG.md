# Evidence Log

## 2026-08-09 — V4 workspace bootstrap

Scope: structural creation of the user-supplied Conversation Foundry topology
and installation of private Russian Doll V4 navigation infrastructure.

Observed:

- 1,493 supplied folders created;
- 332 supplied files created as explicitly marked planned scaffolds;
- project root and private `tools` added to V4 management, yielding 1,495
  managed folders;
- root published label set to `CONVERSATION_FOUNDRY_DEVELOPMENT_WORKSPACE`;
- root navigation contract requires `Conversation Foundry` and
  `V4 navigation integrity` terms.

Validation executed:

- `python3 tools/russian_doll.py fullpass`
- `python3 tools/russian_doll.py doctor`
- `python3 tools/russian_doll.py verify`
- `python3 tools/test_navigation_integrity.py`
- reconciliation of the retained supplied tree against the physical workspace

Result: PASS. There are no unmanaged folders, missing required documents, stale
propagation digests, generated navigation mismatches, or root-navigation
contract issues.

Boundary: this proves only workspace structure and navigation integrity. It is
not evidence of any Conversation Foundry product behavior or release readiness.

## 2026-08-09 — Full-tree navigation restoration

The temporary depth-one presentation setting was removed because Russian Doll
requires complete generated recovery maps, not convenience truncation. The
active V4 configuration and retained bootstrap default now use a maximum depth
of 10. All generated navigation artifacts must be refreshed and verified after
this correction.

## 2026-08-09 — Pass 01 bounded synthetic import vertical slice

Scope: controlled fixture only; no real-provider support claim.

Implemented:

- source preservation with SHA-256/size verification and read-only copied payload;
- synthetic ChatGPT-style text parser with raw-record provenance;
- canonical normalization;
- transactional SQLite import/conversation/message persistence;
- deterministic retrieval and SQLite integrity check;
- developer CLI;
- static current-source AI/network import-surface checks.

Controlled fixture SHA-256:

`ba5ee73fa81a20e10bdcaf8246c5ad70f6fdd347d9e8bcc307237b70f9aca2e0`

Validation commands:

```bash
export PYTHONPATH="$PWD/51_PRODUCT_SOURCE/src"
python3 -m compileall -q 51_PRODUCT_SOURCE/src
python3 31_TESTS/unit/importers/test_chatgpt_synthetic_v1.py
python3 31_TESTS/unit/intake/test_source_custody.py
python3 31_TESTS/unit/storage/test_sqlite_storage.py
python3 31_TESTS/integration/full_pipeline/test_first_vertical_slice.py
python3 31_TESTS/no_ai_runtime/test_pass01_source_dependency_surface.py
python3 31_TESTS/offline_operation/test_pass01_network_import_surface.py
```

Observed result before documentation propagation: 10 tests PASS; SQLite
`integrity_check` returns `ok`; CLI import/retrieval succeeds in a fresh temporary
library.

Boundary: this evidence does not verify a real ChatGPT export, customer package,
product-wide privacy/offline/no-AI behavior, or release readiness.

## 2026-08-09 — Pass 01 closure

Final product validation: 10 tests PASS plus compileall.

Russian Doll active-workspace `fullpass`: PASS at 1,500 managed folders with
0 unmanaged folders, 0 missing docs, 0 propagation issues, 0 generated-navigation
mismatches, and 0 navigation-contract issues. `doctor` also reports 1,500
managed/discovered folders and max depth 10.

Auxiliary `tools/test_navigation_integrity.py`: NOT COMPLETED. Multiple attempts
exceeded the available execution window while operating on a temporary full
workspace copy. Do not represent this check as passed or failed for pass 01.
## 2026-08-09 — Pass 02 streamed-import and local-search foundation

Scope: controlled synthetic/provider-independent development evidence. No real
ChatGPT support claim.

Implemented and tested:

- streamed top-level JSON object-array reader;
- iterator-based parser -> normalization -> transactional SQLite flow;
- multi-chunk 200-conversation import;
- all-or-nothing rollback when a later streamed record fails;
- duplicate resolved mapping-node and parent-cycle rejection;
- explicit SQLite connection closure;
- private raw-JSON/export-ZIP structural profiler and exact selected-record sampler;
- SQLite FTS5 conversation-title/message indexes and maintenance triggers;
- bounded local message/title search and developer CLI;
- environment-specific streamed-reader benchmark.

Primary evidence:

- `36_EVIDENCE_AND_AUDIT/PASS_02_STREAMING_SEARCH_EVIDENCE.md`
- `36_EVIDENCE_AND_AUDIT/pass_02_command_logs/`
- `34_BENCHMARKS/import_speed/PASS_02_STREAMING_READER_BENCHMARK.json`

Final closure state is recorded in
`36_EVIDENCE_AND_AUDIT/PASS_02_CLOSURE_STATUS.md`.

Boundary: no real-provider compatibility, packaged-runtime FTS5 availability,
privacy/offline/no-AI certification, GUI, customer package, or release readiness
is established by this pass.

## 2026-08-09 — Pass 04 canonical export and recovery backup/restore

Scope: controlled synthetic/provider-independent development evidence only. No real ChatGPT compatibility or release claim.

Implemented and tested:

- deterministic canonical ownership export and verification;
- recovery backup from SQLite online snapshot plus current `source_exports/`;
- strict archive member/hash/size/SQLite validation;
- fresh-target staged restore;
- restored source-custody, library-summary, canonical-state, FTS rebuild, and SQLite-integrity checks;
- CLI exercise for export/verify/backup/verify/restore/search;
- 59-test closure harness;
- generated 750-conversation / 2,250-message destroy-and-restore campaign.

Primary evidence:

- `36_EVIDENCE_AND_AUDIT/PASS_04_EXPORT_BACKUP_RESTORE_EVIDENCE.md`
- `36_EVIDENCE_AND_AUDIT/PASS_04_CLOSURE_STATUS.md`
- `36_EVIDENCE_AND_AUDIT/pass_04_command_logs/`

Boundary: canonical export cannot yet be logically imported; backup compatibility across future schemas/platforms is unverified; real provider compatibility and product-wide privacy/offline/no-AI/security/release claims remain blocked. `tools/test_navigation_integrity.py` is deferred/not run by user instruction.


## Pass 06 — private real ChatGPT export compatibility

Used one owner-supplied private old ChatGPT export ZIP as non-shipping evidence. Retained evidence deliberately excludes conversation/message content and IDs. Full source ZIP import accepted 195 conversations / 48,300 messages, built a current FTS index, passed SQLite integrity, and exact re-import reused all 195 stable canonical conversations. Pass 06 also fixed deep-recursion and mature-library rehashing issues exposed by the real dump.

See `36_EVIDENCE_AND_AUDIT/PASS_06_REAL_CHATGPT_EXPORT_EVIDENCE.md` and `36_EVIDENCE_AND_AUDIT/pass_06_command_logs/`.


## 2026-08-09 — Pass 07 Foundry Vault and universal assets

Retained evidence: `36_EVIDENCE_AND_AUDIT/PASS_07_VAULT_ASSET_STORAGE_EVIDENCE.md`.

Verified development outcomes include local Vault creation/projection, universal SHA-256 asset identity, managed/external local locations, common-file preservation/extraction/search, bounded malformed/oversized behavior, cloud-provider hooks marked unimplemented, Vault-aware recovery backup, 195-view projection over the private real old ChatGPT library without retaining private content, and 89/89 closure tests.

Boundary: remote connectors, provider binary attachment recovery, richer multimedia dump behavior, canonical asset ownership portability, packaged PDF dependency, and release readiness remain unverified.

## 2026-08-09 — Pass 09 documentation hardening

Scope: private development documentation/continuity only. Added machine audit + per-folder standing reminder and reconciled stale Pass 6/7/8 control/local docs. Retained regression closure is 33 test files / 104 tests / PASS. Final documentation/navigation counts are retained in `36_EVIDENCE_AND_AUDIT/PASS_09_DOCUMENTATION_HARDENING_EVIDENCE.md` and `PASS_09_CLOSURE_STATUS.md`.

## 2026-08-09 — Pass 09.5 targeted navigation regression

Optimized only `tools/test_navigation_integrity.py`, leaving Russian Doll V4 unchanged. A complete implementation-validation run on the 1,549-folder Conversation Foundry workspace completed `FULL NAVIGATION REGRESSION: PASS` in 52.749 seconds with all required relocation, contract-tamper, four generated-artifact mismatch, repair, and final-verify coverage. See `36_EVIDENCE_AND_AUDIT/PASS_09_5_NAVIGATION_REGRESSION_EVIDENCE.md`. No numerical speedup is claimed because there is no retained comparable completed old full-run timing.

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Pass 10 now contains the Rust long-lived `call_engine` sidecar-supervisor source, but Rust/Cargo are unavailable here, so compilation/native execution/package behavior remains unverified and no native PASS claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.

## Pass 10 closure evidence

See `36_EVIDENCE_AND_AUDIT/PASS_10_GUI_DEVELOPMENT_HOST_EVIDENCE.md` and `PASS_10_CLOSURE_STATUS.md`. Active-workspace retained suite 109/109 PASS; full navigation regression PASS.

## Pass 10 production supervisor source

The existing Tauri source home now contains a long-lived Rust `call_engine` supervisor implementation that uses the configured sidecar/protocol contract. Static source-contract tests pass here; Cargo/native execution remains a separate user-host validation gate.
