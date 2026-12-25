# QA TEST PLAN

1. Confirm this folder appears in `russian_doll_config.json`.
2. Confirm all required docs exist locally.
3. Confirm `FILE_TREE.md` reflects the current payload.
4. Confirm root `START_HERE.md` has a current project digest after edits.
5. Run `python3 tools/russian_doll.py verify --report reports/VERIFY_AFTER_EDIT.md`.
