# Conversation Foundry Development Workflow

1. Begin at `RUSSIAN_DOLL_READ_ME.md`, root `START_HERE.md`, `DOCUMENTATION_DISCIPLINE.md`, and `PROJECT_TRUTH.md`.
2. Run `python3 tools/russian_doll.py doctor`, `python3 tools/russian_doll.py verify`, and `python3 tools/documentation_audit.py` from project root.
3. Enter a work area only after reading its `START_HERE.md`, `BREADCRUMB.md`, `TODO_FINISH_ME.md`, and relevant local contracts/evidence/handoff.
4. Define bounded requirement + acceptance evidence before implementation.
5. Implement/test without broadening claims beyond evidence.
6. Update local README/TODO/contracts plus Class A/B evidence/changelog/handoff as applicable.
7. Propagate changed state/blockers/non-claims into ancestor and root truth, including machine-readable project-control records.
8. Run `sync` if topology changed, then `refresh`, `documentation_audit.py`, `verify`, and `doctor`.
9. Package a new immutable pass ZIP and independently test the archive when producing a handoff artifact.

`tools/test_navigation_integrity.py` is active private regression tooling. Use default/`--full` for complete relocation/tamper evidence; `--fast` is read-only preflight and must be reported as `FULL NAVIGATION REGRESSION: NOT RUN`.

Green navigation/documentation checks are not product, privacy, security, compatibility, packaging, or release approvals.
