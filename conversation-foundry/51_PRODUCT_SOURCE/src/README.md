# Product Python Source Root

Status: **ACTIVE DEVELOPMENT THROUGH PASS 08**

This folder contains the importable `conversation_foundry` Python package. It now includes the conversation pipeline, canonical ownership/recovery, Vault/assets/common-file extraction, storage-provider hooks, and Python desktop-sidecar boundary.

The runtime is no longer accurately described as stdlib-only: Pass 07 introduced declared `pypdf>=5.9,<6` for PDF extraction, and PyInstaller is an optional development packaging dependency rather than product runtime logic.

Remote/cloud connector hooks remain unimplemented. Tauri/React packaging remains separate and unverified.
