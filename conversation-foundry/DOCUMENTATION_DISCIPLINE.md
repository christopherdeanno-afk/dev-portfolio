# Conversation Foundry Documentation Discipline

Status: **ACTIVE PRIVATE DEVELOPMENT CONTRACT**

Documentation is part of implementation. A substantive change is not complete until the code/data/configuration change, its evidence, its local documentation, and the affected ancestor/root truth agree.

## Standing rule for every managed folder

Before changing a folder:

1. Read its `START_HERE.md` completely enough to understand purpose and generated navigation.
2. Read local `BREADCRUMB.md` and `TODO_FINISH_ME.md`.
3. For Class A/B folders, read the relevant local `README.md`, requirements/contracts, `HANDOFF.md`, and evidence/test documents before changing behavior.
4. Read upward until the project-level boundary and non-claims are understood.

After a substantive change:

1. Update the local document that owns the changed truth. Do not put every fact in every file.
2. Update `TODO_FINISH_ME.md` so completed work is checked/removed and new known work is explicit.
3. In Class A/B scopes, update `EVIDENCE_LOG.md`, `CHANGELOG.md`, and `HANDOFF.md` when behavior/status/evidence changes.
4. Update requirements/contracts when the contract changed; do not rewrite them merely to describe implementation detail.
5. Propagate changed state, blockers, evidence, risks, and non-claims to the nearest Class B/A ancestors and root truth/control documents.
6. Update machine-readable project-control JSON when current pass, scope, risks, claims, or evidence mapping changes.
7. Run `python3 tools/documentation_audit.py`.
8. Run Russian Doll `sync` if folders were added, then `refresh`, `verify`, and `doctor` before handoff.

## Class-specific expectation

### Class C — compact leaf navigation

Class C folders intentionally remain lightweight. They do not need custom essays merely because they exist. `START_HERE.md`, `BREADCRUMB.md`, `TODO_FINISH_ME.md`, `README.md`, and generated trees are sufficient while a folder is planned. When a Class C folder becomes substantively active, update its local README/TODO and record execution evidence/status in the nearest owning Class B evidence/handoff documents.

### Class B — operational subsystem truth

Class B folders are expected to carry usable local state: purpose/scope, current implementation status, requirements/contracts, evidence, changelog, blockers/non-claims, tests, and handoff. An activated Class B area must not continue to say only “planned scaffold.”

### Class A — project truth

The root owns cross-project truth and continuity. Every pass must reconcile at least:

- `PROJECT_TRUTH.md`
- `CURRENT_STATUS.md`
- `HANDOFF.md`
- `STATUS_DASHBOARD.md`
- `TODO_FINISH_ME.md`
- `CHANGELOG.md`
- `EVIDENCE_LOG.md`
- `RELEASE_GATE.md` when release blockers/claims change
- `00_PROJECT_CONTROL/current_pass.json`
- `00_PROJECT_CONTROL/project_state.json`
- scope/risk/truth-register JSON affected by the pass

## Evidence and claims

A document may record only what the evidence supports. Keep these concepts separate:

- planned architecture;
- source/scaffold exists;
- executable behavior tested;
- real-provider evidence;
- platform/package evidence;
- product-wide guarantee;
- release approval.

A green Russian Doll `verify` proves generated navigation consistency only. A green documentation audit proves selected documentation/control consistency only. Neither proves product correctness, security, privacy, offline behavior, AI-free behavior, portability, packaging, or release readiness.

## Planned folders are allowed to stay planned

Do not create fake activity just to make documentation look complete. Thousands of scaffold folders exist specifically to reserve future architecture. It is correct for them to remain compact and explicitly incomplete until work reaches them.

The failure mode this contract prevents is the opposite: implementation becomes real while local documentation still says “planned scaffold,” or root control records continue to point at an older pass.

## Future-instance reminder

If you change behavior and leave without updating the owning docs, evidence, handoff, and ancestor truth, **the pass is not finished**. If documentation and executable evidence disagree, treat the documentation claim as untrusted until the discrepancy is reconciled and recorded.

Never use `russian_doll.py upgrade` casually on a mature workspace: it force-rewrites required documents from templates and can destroy hand-maintained local truth. Prefer targeted edits plus `refresh`/`verify` unless a deliberate template migration is being performed.
