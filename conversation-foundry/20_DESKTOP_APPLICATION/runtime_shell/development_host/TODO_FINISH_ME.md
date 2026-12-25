# TODO — Lightweight GUI Development Host

Status: **PASS 10 BASELINE IMPLEMENTED/TESTED**

Completed in Pass 10:
- [x] loopback-only lightweight HTTP host;
- [x] temporary TypeScript compile output;
- [x] reuse the production allowlisted `DesktopOperationDispatcher`;
- [x] configured native-file workflow simulation;
- [x] drag/drop event simulation;
- [x] safe record-only reveal/open-default actions;
- [x] bounded request body;
- [x] automated compile/HTTP/engine integration tests.

Future work:
- [ ] expand canonical GUI screens and workflows without bypassing `FoundryDesktopAPI`;
- [ ] add deterministic UI-state fixtures for offline/removable/remote storage states as those product states become executable;
- [ ] add browser-render automation only when the execution environment can support it reliably;
- [ ] keep production Tauri-only behavior tested separately on a native build host.

After every substantive change, update this README/TODO and the owning `runtime_shell` evidence/handoff before Russian Doll refresh.
