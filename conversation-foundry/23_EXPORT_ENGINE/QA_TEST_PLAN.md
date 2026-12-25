# Export Engine QA Test Plan

Current Pass 04 checks:

- identical logical library state -> byte-identical canonical export in current runtime;
- exact expected ZIP member set;
- payload SHA-256 and count parity;
- canonical identity/organization records present;
- source custody/private/Russian Doll material excluded by construction;
- tampered payload rejected;
- CLI create/verify round trip passes.

Evidence: `36_EVIDENCE_AND_AUDIT/PASS_04_EXPORT_BACKUP_RESTORE_EVIDENCE.md` and `pass_04_command_logs/`.
