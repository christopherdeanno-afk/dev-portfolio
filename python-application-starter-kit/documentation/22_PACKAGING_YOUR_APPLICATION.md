# 22 — Packaging Your Application

> **STATUS: WORKING VERIFIED SOURCE ZIP AND GENERATED PROJECT PACKAGING; INSTALLERS DO NOT EXIST**

Package the starter kit with:

```bash
python scripts/package_release.py
```

Normal packaging runs compilation, tests, the project-truth audit, installation verification, and a clean virtual-environment wheel install. It excludes runtime/private artifacts, writes exactly one generated release manifest, creates a SHA-256 file, and structurally verifies the ZIP.

Verify a received archive again:

```bash
python scripts/verify_release_archive.py path/to/archive.zip   --checksum path/to/archive.zip.sha256   --run-tests   --run-isolated-install
```

## NOT FINISHED

No Windows executable, macOS bundle, Linux package, signing, notarization, installer UI, or updater exists.
