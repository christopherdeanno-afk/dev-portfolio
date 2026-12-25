# TODO — Native File Workflows

FINISH_ME_STATUS: INCOMPLETE

Current boundary: contracts/source hooks exist for native open/save/folder selection, drag/drop, reveal, and open-default; actual Tauri native execution is unverified.

- [x] route selected/dropped absolute paths into existing Foundry APIs
- [x] avoid hardcoded OS file-manager executables
- [ ] compile/test native dialog behavior on Linux/Windows/macOS
- [ ] compile/test drag/drop path handling on supported platforms
- [ ] compile/test reveal/open-default behavior on supported platforms
