# Sidecar Binary Staging

The production Tauri bundle expects a platform-specific binary named from the base:

`conversation-foundry-sidecar`

Tauri requires target-triple suffixes for bundled external binaries. This directory intentionally contains no executable in Pass 08 because the current build host does not have the Rust toolchain and PyInstaller packaging has not yet been performed/verified here.
