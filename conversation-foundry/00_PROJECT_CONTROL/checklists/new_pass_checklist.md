# New Pass Checklist

- [ ] start from an immutable prior pass archive in a new working folder
- [ ] read `RUSSIAN_DOLL_READ_ME.md`, root `START_HERE.md`, `DOCUMENTATION_DISCIPLINE.md`, `PROJECT_TRUTH.md`, `HANDOFF.md`, `CURRENT_STATUS.md`, `SYSTEM_BOUNDARIES.md`, and `RELEASE_GATE.md`
- [ ] run `python3 tools/russian_doll.py doctor`
- [ ] run `python3 tools/russian_doll.py verify`
- [ ] run `python3 tools/documentation_audit.py`
- [ ] select the bounded work area and read its local START_HERE/BREADCRUMB/TODO/contracts/evidence/handoff before edits
- [ ] define what evidence will distinguish implemented/tested from planned/unverified
- [ ] preserve private/customer boundaries and current explicit deferrals
