# Backup and Restore Changelog

## 2026-08-09 — Pass 04

- Activated current-schema recovery backup version 1.
- Added SQLite online snapshot and source-custody inclusion.
- Added strict member/hash/size/SQLite validation.
- Added fresh-target staged restore with source-custody, summary, canonical-state, FTS, and SQLite checks.
- Added tamper/existing-target failure coverage and large synthetic destroy/restore evidence.
