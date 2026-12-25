# Canonical React Source

Status: **ACTIVE PASS 10**

`desktopApi.ts` defines the host contract. `foundryApp.ts` contains the canonical host-independent UI. `developmentDesktopApi.ts` implements the constrained development adapter. `devBootstrap.ts` binds that adapter to a host-provided React runtime.

Do not import `@tauri-apps/*` from `foundryApp.ts`. Native behavior belongs in host adapters so development and production hosts exercise the same application logic.
