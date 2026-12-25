# Russian Doll / Documentation CLI Reference

Private development infrastructure version: **Russian Doll 4.1.0 documentation-hardened workspace**.

Run commands from the Conversation Foundry project root.

## Read-only orientation

```bash
python3 tools/russian_doll.py doctor
python3 tools/russian_doll.py verify
python3 tools/documentation_audit.py
```

- `doctor` reports environment/config/navigation counts.
- `verify` reconstructs expected generated navigation and requires exact agreement.
- `documentation_audit.py` checks required documentation, per-folder standing reminders, current-pass control consistency, activated Class-B stale-template contradictions, and local Markdown links.

None of these commands verifies product or release correctness.

## After intentional workspace changes

```bash
python3 tools/russian_doll.py sync
python3 tools/russian_doll.py scaffold
python3 tools/russian_doll.py refresh
python3 tools/documentation_audit.py
python3 tools/russian_doll.py verify
python3 tools/russian_doll.py doctor
```

Use `sync` when folders have been added/removed from the managed topology. `scaffold` creates missing required navigation docs but does not replace existing human-written truth. `refresh` regenerates scoped trees/digests. `fullpass` combines scaffold + refresh + verify.

## Upgrade warning

`python3 tools/russian_doll.py upgrade` force-rewrites required documents from the current templates. On this mature workspace it must be treated as a deliberate migration operation, not a routine refresh.

## Navigation regression

`python3 tools/test_navigation_integrity.py` runs the complete relocation/tamper regression by default. `--full` is explicit full mode. `--fast` runs only a read-only full-workspace verify preflight and prints `FULL NAVIGATION REGRESSION: NOT RUN`. Full mode emits numbered phase progress, configurable heartbeats (`--heartbeat-seconds`, default 30), and phase/total timings.
