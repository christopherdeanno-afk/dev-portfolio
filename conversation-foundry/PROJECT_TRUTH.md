# Project Truth

Status: **PASS 09.5 TARGETED NAVIGATION-REGRESSION FIX; PASS 08 FUNCTIONAL STATE RETAINED; RELEASE BLOCKED**

## Verified development truth retained through Pass 08

- Russian Doll is private development/navigation infrastructure and is not customer runtime material.
- Executable Python product source lives under `51_PRODUCT_SOURCE/src/conversation_foundry/`.
- Retained tests cover bounded source custody; streamed ChatGPT JSON/ZIP ingestion for the observed profile; canonical SQLite storage; FTS5 conversation/message search; stable exact identity/observation history; tags/folders/favorites; deterministic canonical ownership export/fresh import; current-schema recovery backup/fresh restore; Foundry Vault; universal local assets; bounded common-file extraction/asset search; and the versioned Python desktop sidecar boundary.
- One owner-supplied private old ChatGPT export is the only real-provider generation evidence. The verified path imported 195 conversations / 48,300 message nodes. Raw private dump bytes, private message text, private IDs, and generated private Vault views are not retained in the project workspace.
- `Foundry_Vault/` is a human-readable storage/presentation surface; canonical SQLite IDs, relationships, organization state, and SHA-256 asset identity remain authoritative.
- Universal assets may have multiple locations. Local `managed_copy` and `external_reference` behavior is implemented; remote/cloud/network/removable entries are hooks unless separately implemented/evidenced.
- Verified common-file extraction/search fixtures include TXT, Markdown, JSON, JSONL, CSV, TSV, HTML, XML, source code, EPUB, and PDF. PDF development extraction uses declared `pypdf>=5.9,<6`.
- PNG/WAV/MP4/unknown binaries are preserved/classified in controlled tests without fabricated text-extraction claims.
- Recovery backup includes current Vault files and verifies managed asset hashes after fresh restore.
- Canonical ownership export v1 still excludes universal asset/Vault bytes.
- Pass 08 verifies Python `conversation_foundry.desktop_ipc` v1 over bounded stdin/stdout JSON-lines, explicit operation allowlisting, multi-request lifecycle/EOF shutdown, absolute desktop path handoff, and Vault asset ingest/search through the sidecar.
- Accepted desktop direction is React presentation + Tauri 2 native shell + frozen Python sidecar. The Tauri/React shell is source/config scaffold only until compiled and exercised on an equipped host.

## Pass 09 documentation truth

- Every managed folder already carried Russian Doll navigation documents, but deep planned Class-C folders intentionally did not carry custom pass narratives.
- Pass 09 formalizes that distinction: planned folders may stay compact; activated Class-B areas must carry meaningful local state/evidence/handoff and may not remain mislabeled as mere planned scaffold.
- Generated `START_HERE.md` now carries a standing documentation-duty reminder in every managed folder.
- `DOCUMENTATION_DISCIPLINE.md` defines what must be read before edits and what must be updated after substantive work.
- `tools/documentation_audit.py` checks required docs, standing reminders, current-pass control coherence, stale activated-Class-B templates, evidence references, and local Markdown links.
- Pass 09 corrected stale machine control state and local subsystem documentation discovered during the audit. This is documentation consistency work; it does not add product capability.

## Important non-claims / planned work

- Compatibility with current/future ChatGPT export generations beyond the one old private dump is not guaranteed.
- Provider pointer metadata is not recovered binary attachment bytes. The richer image/audio dump remains future private evidence.
- OCR, image understanding, transcription, media playback, and provider binary recovery are not implemented.
- DOCX/ODT/RTF/XLS/XLSX/ODS and many other formats do not yet have verified extraction.
- Cloud/network/removable connectors, authentication, synchronization, mirroring, cache-on-demand, and remote availability monitoring are not implemented.
- Canonical asset-byte ownership portability is not implemented.
- Tauri/Rust compilation, React/npm build, frozen Python sidecar packaging, installers, signing, updates, isolated customer install, and broad platform verification are not implemented/verified.
- No product-wide privacy/security/offline/no-AI guarantee or release readiness is established.
- A green Russian Doll verify or documentation audit is not a product/release approval.
- Pass 09.5 lifts the prior deferral only for the targeted private navigation-regression fix. The optimized full regression completed on the complete 1,549-folder workspace without changing Russian Doll V4, reducing depth, hiding branches, or sampling managed folders.


## Pass 09 closure evidence

- Retained product/development regression: **33 files / 104 tests / PASS** with 0 failed or timed-out files.
- Documentation audit: **1,549 managed folders / 0 issues / 0 warnings / PASS**.
- Russian Doll final active-workspace closure: **1,549 managed / 1,549 discovered / 0 unmanaged / 0 missing docs / 0 propagation mismatches / 0 navigation-contract issues / depth 10 / PASS**.
- `tools/test_navigation_integrity.py`: **DEFERRED BY USER / NOT RUN**.
- These closure results do not broaden Pass 08 product capability claims or clear release gates.

## Pass 09.5 targeted navigation-regression truth

- `tools/test_navigation_integrity.py` remains the **full** relocation/tamper regression by default; `--full` is explicit equivalent behavior.
- `--fast` is read-only full-workspace `verify` preflight only and prints `FULL NAVIGATION REGRESSION: NOT RUN`; it is not release/pass evidence for relocation/tamper coverage.
- Full mode creates one relocated copy, omitting only names from active `tree.ignore_names`, refreshes/verifies that baseline once, checks configured root-label preservation, verifies root-purpose/navigation-contract tamper detection, verifies all four required generated-artifact mismatches in one complete verify, repairs with one refresh, and finishes with one complete verify.
- Full mode emits numbered phase progress, per-phase timings, and configurable subprocess heartbeats (default 30 seconds).
- Actual implementation validation on Conversation Foundry completed in 52.749 seconds; see `36_EVIDENCE_AND_AUDIT/PASS_09_5_NAVIGATION_REGRESSION_EVIDENCE.md`. No numerical speedup claim is made because the old full regression did not complete under retained comparable evidence.
- SHA-256 evidence is retained to prove `tools/russian_doll.py` itself was not modified by this patch.

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Pass 10 now contains the Rust long-lived `call_engine` sidecar-supervisor source, but Rust/Cargo are unavailable here, so compilation/native execution/package behavior remains unverified and no native PASS claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.

## Pass 10 closure evidence

Active workspace: 34 test files / 109 tests PASS; documentation audit 1,550 managed / 0 issues / 0 warnings; Russian Doll verify/doctor green at 1,550 managed/discovered, depth 10; complete navigation regression PASS in 46.896 seconds. Archive-level verification remains a separate post-freeze requirement.
