# Backup and Restore Requirements

## Current verified bounded requirements

- Backup output must be outside the source library.
- Backup must use a consistent SQLite online-backup snapshot rather than copying a live SQLite file blindly.
- Snapshot must pass SQLite `integrity_check` before archive creation.
- Current recovery scope includes the SQLite snapshot plus regular files under `source_exports/`.
- Manifest must record format/version, library summary, deterministic canonical-state SHA-256, restore contract, and per-file path/size/SHA-256/read-only metadata.
- Verification must reject missing/unexpected/duplicate/unsafe members, hash/size mismatch, invalid manifest, or invalid SQLite snapshot.
- Restore target must not already exist in the current contract.
- Restore must stage files first, verify source custody and logical parity, rebuild FTS, recheck integrity, then promote staging.
- Failed restore must not overwrite an existing library.

## Still planned

Cross-version migration, in-place restore/conflict resolution, encrypted/incremental backups, retention/rotation, arbitrary future library-file coverage, cross-platform parity, and customer UI.
