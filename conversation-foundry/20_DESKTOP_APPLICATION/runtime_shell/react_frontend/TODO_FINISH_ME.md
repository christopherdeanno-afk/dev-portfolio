# TODO — Canonical React Frontend

Status: **PARTIALLY IMPLEMENTED — PASS 10**

Completed:
- [x] define host-neutral `FoundryDesktopAPI`;
- [x] implement canonical React app factory outside Tauri-specific source;
- [x] add development-host adapter and bootstrap;
- [x] compile canonical TypeScript without local `node_modules` in the constrained host;
- [x] make Tauri wrapper consume this same canonical app source.

Still required:
- [ ] product UX/design refinement;
- [ ] pagination/virtualization for large libraries;
- [ ] richer conversation viewer and asset detail views;
- [ ] accessibility and keyboard-navigation campaign;
- [ ] native Tauri compile/runtime validation on equipped hosts;
- [ ] release-grade frontend dependency lock/audit/build evidence.
