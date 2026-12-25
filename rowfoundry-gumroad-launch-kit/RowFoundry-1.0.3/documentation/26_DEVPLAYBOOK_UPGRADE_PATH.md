# 26 — Dev Playbook Upgrade Path

> **STATUS: PARTIAL ROADMAP**

The current core follows several fail-fast principles: explicit validation, no silent data fallback, destructive confirmation, integrity checks, readable status, and tests around real behavior.

Future upgrades should add:

- first-class structured diagnostics and traceback capture
- a `logic_path.py` standalone command that can inspect generated/custom components dynamically
- expansion slots and validated plugin contracts
- GUI path swapping through configuration
- atomic source-editing utilities
- migration planning and rollback
- end-to-end smoke tests that run the actual generated product

Do not add architectural slots merely to claim completion. Each slot should have an executable contract and validation test.
