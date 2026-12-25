# Tools

Status: **ACTIVE PRIVATE DEVELOPMENT INFRASTRUCTURE — DO NOT SHIP**

This folder contains workspace/bootstrap/navigation/documentation tooling. These tools support development continuity; they are not Conversation Foundry customer runtime dependencies.

Current boundaries:

- `russian_doll.py` remains Russian Doll V4 navigation engine; Pass 09.5 does not modify it.
- `documentation_audit.py` checks selected documentation/control consistency; green audit is documentation evidence only.
- `test_navigation_integrity.py` is the full V4 relocation/tamper regression by default. `--full` is explicit full mode; `--fast` is read-only verify preflight only.
- Full regression uses one relocated copy, complete verifier scans, separate navigation-contract tamper detection, combined four-artifact generated mismatch detection, one refresh repair, and a final complete verify.
- Full mode emits phase progress, configurable heartbeats, and timing evidence.
- Customer packaging must exclude this private tooling.
