# Third Party Licenses

Status: **DEVELOPMENT DEPENDENCY INVENTORY STARTED — RELEASE LICENSE AUDIT NOT COMPLETE**

Pass 07 introduces one declared runtime dependency for the current development source package:

| Package | Declared range | Verified installed development version | Installed metadata license expression | Purpose |
|---|---|---|---|---|
| `pypdf` | `>=5.9,<6` | `5.9.0` | `BSD-3-Clause` | deterministic PDF text extraction |

The license expression above is taken from the installed package metadata in the Pass 07 development environment. It is not a substitute for a release-time third-party notice/license audit.

Before customer packaging:

- resolve and inventory every transitive/runtime dependency actually shipped;
- retain required license/notice texts in the customer package;
- verify package versions and licenses in the isolated build environment;
- verify PDF extraction in the packaged runtime;
- update this file from development inventory into an audited release inventory.
