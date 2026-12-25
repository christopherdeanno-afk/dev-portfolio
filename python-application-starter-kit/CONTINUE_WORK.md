# CONTINUE WORK — AFTER VERSION 0.3.1

> # DONE: PASS 04A CLOSES THE CONFIRMED ATTACHMENT/RESTORE FAILURE-SEMANTICS DEFECTS.
>
> # NOT FINISHED: THE SYSTEM STILL LACKS ADVANCED RELATIONSHIP UX, DESTRUCTIVE MIGRATIONS, AUTHENTICATION, PLATFORM OUTPUTS, AND COMMERCIAL RELEASE COMPLETION.
>
> # NEXT: BUILD ONE TESTED RELATIONSHIP-QUERY VERTICAL SLICE. DO NOT START MANY FEATURES AT ONCE.

## Read first

1. `CURRENT_STATE.md`
2. `PASS_04A_HARDENING_REPORT.md`
3. `TODO.md`
4. `documentation/16_ATTACHMENTS_AND_FILE_STORAGE.md`
5. `documentation/18_BACKUP_AND_RESTORE.md`
6. `documentation/23_SECURITY_AND_RELEASE_CHECKLIST.md`

## Non-negotiable rules established in Pass 04A

- A browser request that reports failure must not silently keep earlier changes from that same operation.
- Validate every upload before live mutation.
- Keep database mutation inside an explicit transaction.
- Treat file promotion as compensatable work and test every failure boundary.
- Never replace live restore state before staged database and binaries pass validation.
- Preserve durable recovery information until the new state is verified.
- Reject backup definition mismatches by default.
- Enforce preview policy at both rendering and serving boundaries.
- Stream browser file transfer; do not restore whole-body buffering.
- Keep loopback binding as the default.
- Do not describe CSRF/origin protection as authentication.
- Every feature pass must update tests, `CURRENT_STATE.md`, `TODO.md`, this file, `WORK_LOG.md`, the relevant numbered documentation, and a pass report.
- Every document must separate **DONE**, **PARTIAL**, **NOT FINISHED**, and **NEXT** where applicable.

## Recommended next vertical slice

Implement join-aware relationship reads and searchable selectors:

1. Define a repository/read-model API that can return relationship display values without N+1 queries.
2. Add deterministic label disambiguation.
3. Add paginated selector search.
4. Add relationship filters to browser list views.
5. Measure query count and latency.
6. Preserve current configuration compatibility.
7. Add tests before changing browser behavior.
8. Update all truth documents.

## Required validation before the next handoff

```bash
python -m compileall -q src scripts tests
python -m pytest
python scripts/audit_project_truth.py
python scripts/verify_installation.py
python scripts/verify_isolated_install.py
python scripts/package_release.py
```

Then extract the exact produced ZIP into a fresh directory and repeat the core checks from that extracted copy.
