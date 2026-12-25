# Tools Handoff

Current status: Russian Doll 4.1.0 remains the unmodified V4 engine. Pass 09.5 targets only `test_navigation_integrity.py`.

Last verified evidence: `../36_EVIDENCE_AND_AUDIT/PASS_09_5_NAVIGATION_REGRESSION_EVIDENCE.md`.

Regression contract: no mode flag or `--full` runs the complete one-copy relocation/tamper sequence. `--fast` performs only read-only full-workspace verify and must print `FULL NAVIGATION REGRESSION: NOT RUN`.

Do not optimize by reducing max depth, truncating trees, hiding branches, sampling managed folders, removing relocation/tamper checks, or weakening verifier failures.

Documentation updated: Pass 09.5 targeted patch.

Next action: preserve these contracts and keep tooling out of customer packages.
