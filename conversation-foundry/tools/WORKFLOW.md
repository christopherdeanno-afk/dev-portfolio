# WORKFLOW

1. Audit/verify the current workspace.
2. Read local tools documentation and project documentation contract.
3. Implement only bounded private-tool changes.
4. Update local tools truth/evidence/handoff and affected root/control truth before refresh.
5. Run documentation audit, Russian Doll refresh/verify/doctor.
6. Use `test_navigation_integrity.py --fast` only as preflight.
7. Use default/`--full` for complete relocation/tamper evidence.
8. Package only after full regression and closure checks are truthful.
