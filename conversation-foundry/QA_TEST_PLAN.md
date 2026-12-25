# QA Test Plan

Current closure policy:

1. compile current executable source when source/tooling changed;
2. execute the retained product test surface when product/runtime code changed, with resource warnings promoted to failures where the existing harness requires it;
3. execute focused tests for changed private tooling/infrastructure;
4. retain exact evidence for changed behavior rather than generalizing from unrelated tests;
5. run `python3 tools/documentation_audit.py` after documentation/control updates;
6. run Russian Doll `sync` if topology changed, then `refresh`, `verify`, and `doctor`;
7. when navigation-regression evidence is required, run default/`--full`; `--fast` is preflight only and must explicitly report that full regression was not run;
8. remove transient caches before packaging;
9. create a new immutable development-workspace ZIP outside the working tree;
10. integrity-test and separately re-extract the ZIP, then rerun the applicable closure checks against the artifact itself.

No controlled fixture or documentation check may be generalized into unsupported provider/platform/privacy/security/offline/no-AI/release claims.

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Pass 10 now contains the Rust long-lived `call_engine` sidecar-supervisor source, but Rust/Cargo are unavailable here, so compilation/native execution/package behavior remains unverified and no native PASS claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.
