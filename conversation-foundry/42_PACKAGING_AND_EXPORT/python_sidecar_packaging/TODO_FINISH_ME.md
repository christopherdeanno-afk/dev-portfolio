# TODO — Python Sidecar Packaging

FINISH_ME_STATUS: INCOMPLETE

Current boundary: host-targeted PyInstaller build contract/script exists; no frozen sidecar or Tauri bundle was produced in Pass 08.

- [x] define target-specific sidecar basename/build contract
- [x] declare PyInstaller optional development dependency
- [ ] execute PyInstaller build on supported target hosts
- [ ] verify bundled pypdf/runtime dependencies and licenses
- [ ] integrate target binary with Tauri externalBin packaging
- [ ] isolated-install/launch/shutdown tests before package claims
