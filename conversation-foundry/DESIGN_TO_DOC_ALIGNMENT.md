# Design to Documentation Alignment

## Alignment rule

Architecture, executable behavior, evidence, and documentation must converge before a pass closes. The project intentionally distinguishes planned scaffold from source scaffold, tested development behavior, real-provider evidence, packaged behavior, and release claims.

## Ownership map

- Product-wide verified/non-verified truth: `PROJECT_TRUTH.md`, `CURRENT_STATUS.md`, `RELEASE_GATE.md`.
- Current continuation route: `HANDOFF.md`.
- Machine-readable pass/scope/claim state: `00_PROJECT_CONTROL/` JSON records.
- Local subsystem state: nearest Class-B README/requirements/evidence/changelog/handoff.
- Deep leaf state: Class-C README/TODO plus evidence in nearest owning Class-B area.
- Architecture decisions: `00_PROJECT_CONTROL/architecture_decisions/accepted/`.
- Observed proof: `36_EVIDENCE_AND_AUDIT/`.
- Documentation maintenance contract: `DOCUMENTATION_DISCIPLINE.md`.

## Parity checks

Before pass closure:

1. changed implementation and contracts agree;
2. evidence supports every promoted claim;
3. TODOs/blockers/non-claims are current;
4. machine control state identifies the current pass/evidence;
5. `python3 tools/documentation_audit.py` passes;
6. Russian Doll refresh/verify/doctor pass;
7. artifact/package verification is separate and required if an artifact is produced.
