# Testing Guide

> **STATUS: WORKING AUTOMATED TEST AND RELEASE GATES — NOT COMPLETE PLATFORM CERTIFICATION**

## Core commands

```bash
python -m compileall -q src scripts tests
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m mypy
python scripts/audit_project_truth.py
python scripts/verify_installation.py
python scripts/verify_isolated_install.py
python scripts/package_release.py
```

## V1 hardening focused failures

```bash
python -m pytest -q tests/test_pass04a_hardening.py
```

That file covers:

- all-or-nothing multi-upload browser update;
- restore staging failure;
- failures at multiple database/attachment swap phases;
- interrupted-restore startup recovery;
- application-definition mismatch rejection;
- global and field preview policy;
- streamed download behavior;
- CSRF and cross-origin rejection;
- non-loopback opt-in;
- bounded streaming multipart parsing.

## Release rule

Do not stop at a source-tree pass. Package the release, verify its manifest and checksum, extract the exact ZIP into a clean directory, then rerun compilation, tests, truth audit, working-core verification, and isolated installation from that extraction.

## NOT FINISHED

- Observed remote CI results
- Independent execution on every supported operating system
- Windows/macOS/Linux beginner-flow matrix
- Performance, soak, fuzz, and adversarial security testing
- Power-loss testing on multiple filesystems
- Formal penetration test
