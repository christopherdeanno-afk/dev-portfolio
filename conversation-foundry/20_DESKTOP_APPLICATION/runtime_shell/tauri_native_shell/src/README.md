# Tauri Frontend Adapter Source

Status: **PASS 10 SOURCE PRESENT / NATIVE BUILD UNVERIFIED**

`App.tsx` is intentionally thin and imports the canonical GUI from `../../react_frontend/src/foundryApp`. `desktopBridge.ts` owns Tauri-specific native dialog, save, drag/drop, opener, and `invoke("call_engine")` behavior.

The adapter source is part of the production design, but this execution environment cannot compile or run Tauri. Keep native claims evidence-scoped.
