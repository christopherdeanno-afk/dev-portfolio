# TODO — Data Integrity

FINISH_ME_STATUS: INCOMPLETE

Current boundary: Active bounded integrity boundary: SQLite integrity checks, source/backup/archive hashes, canonical-state parity, managed-asset hash verification, and fail-closed restore checks exist; full repair engine remains planned.

Remaining work:
- [ ] add repair mechanisms separately from detection/verification
- [ ] preserve fail-closed behavior on hash/parity/integrity mismatch
